"""Shared plumbing for sync.py, gate.py and retrieve.py: paths, keys, and the Graphiti connection.

Nothing here decides what a fact means. Configuration comes from _graph/.env (gitignored):
    CITED_BRAIN_LLM_URL      default http://localhost:11434/v1   (Ollama's OpenAI-compatible endpoint)
    CITED_BRAIN_LLM_MODEL    default cited-brain-qwen2.5:7b  (qwen2.5:7b with a 16k context; see _graph.Modelfile)
    CITED_BRAIN_LLM_MAX_TOKENS default 4096       (cap per answer, so a runaway answer cannot fill the context)
    CITED_BRAIN_EMBED_MODEL  default nomic-embed-text
    CITED_BRAIN_EMBED_DIM    default 768
    CITED_BRAIN_OUTPUT_MODE  default json_schema  (constrained decoding; json_object only if Ollama refuses it)
"""
import os

# Graphiti reports usage by default. cited-brain sends nothing anywhere: force it off before any import.
os.environ["GRAPHITI_TELEMETRY_ENABLED"] = "false"

import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
CAPTURES = ROOT / "stages" / "01_capture" / "output"
SYNC_OUT = ROOT / "stages" / "03_sync" / "output"
GRAPH_DIR = ROOT / "_graph"
GRAPH_FILE = GRAPH_DIR / "cited-brain.rl"
SHELVES = ("areas", "people", "topics")
GROUP_ID = "cited-brain"
TZ = ZoneInfo("America/Chicago")
STAMP = re.compile(r"^(\d{4}-\d{2}-\d{2}-\d{4})-")


def load_env():
    env = GRAPH_DIR / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def rel(path):
    """Capture path relative to cited-brain/, with forward slashes: the episode name and provenance key."""
    return Path(path).resolve().relative_to(ROOT).as_posix()


def capture_time(path):
    """Event time from the file name YYYY-MM-DD-HHMM-slug.md, in America/Chicago."""
    m = STAMP.match(Path(path).name)
    if not m:
        raise ValueError(f"capture name has no YYYY-MM-DD-HHMM stamp: {Path(path).name}")
    return datetime.strptime(m.group(1), "%Y-%m-%d-%H%M").replace(tzinfo=TZ)


def status(path):
    text = Path(path).read_text(encoding="utf-8")
    if text.startswith("---"):
        end = text.find("\n---", 3)
        for line in text[3:end].splitlines():
            if line.strip().startswith("status:"):
                return line.split(":", 1)[1].strip()
    return None


def sorted_captures():
    """Captures with status: sorted, oldest first. Never reads _private/."""
    files = [p for p in CAPTURES.glob("*.md") if p.name != "_index.md"]
    return sorted((p for p in files if status(p) == "sorted"), key=lambda p: p.name)


def citing_lines(capture_name):
    """Every note line in the public shelves that links to this capture: (note path, line)."""
    stem = capture_name.rsplit("/", 1)[-1]
    hits = []
    for shelf in SHELVES:
        for note in sorted((ROOT / shelf).rglob("*.md")):
            if note.name in ("_index.md", "CONTEXT.md"):
                continue
            for line in note.read_text(encoding="utf-8").splitlines():
                if stem in line and "](" in line:
                    hits.append((rel(note), line.strip()))
    return hits


class NoRerank:
    """Keeps search order. Stops Graphiti from building its default OpenAI reranker."""

    async def rank(self, query, passages):
        return [(p, 1.0 - i / max(len(passages), 1)) for i, p in enumerate(passages)]


async def open_driver():
    from graphiti_core.driver.relate_driver import RelateDriver

    GRAPH_DIR.mkdir(exist_ok=True)
    return await RelateDriver.open(str(GRAPH_FILE))


async def connect(driver=None, llm=None, embedder=None):
    """A Graphiti bound to the local file and local Ollama. Pass llm/embedder to override in tests."""
    from graphiti_core import Graphiti
    from graphiti_core.cross_encoder.client import CrossEncoderClient
    from graphiti_core.embedder.openai import OpenAIEmbedder, OpenAIEmbedderConfig
    from graphiti_core.llm_client.config import LLMConfig
    from graphiti_core.llm_client.openai_generic_client import OpenAIGenericClient

    load_env()
    url = os.environ.get("CITED_BRAIN_LLM_URL", "http://localhost:11434/v1")
    if llm is None:
        model = os.environ.get("CITED_BRAIN_LLM_MODEL", "cited-brain-qwen2.5:7b")
        llm = OpenAIGenericClient(
            LLMConfig(api_key="ollama", model=model, small_model=model, base_url=url),
            max_tokens=int(os.environ.get("CITED_BRAIN_LLM_MAX_TOKENS", "4096")),   # Graphiti's default is 16384
            structured_output_mode=os.environ.get("CITED_BRAIN_OUTPUT_MODE", "json_schema"),
        )
    if embedder is None:
        embedder = OpenAIEmbedder(OpenAIEmbedderConfig(
            api_key="ollama", base_url=url,
            embedding_model=os.environ.get("CITED_BRAIN_EMBED_MODEL", "nomic-embed-text"),
            embedding_dim=int(os.environ.get("CITED_BRAIN_EMBED_DIM", "768")),
        ))
    rerank = type("CitedBrainNoRerank", (NoRerank, CrossEncoderClient), {})()
    g = Graphiti(graph_driver=driver or await open_driver(), llm_client=llm,
                 embedder=embedder, cross_encoder=rerank)
    await g.build_indices_and_constraints()
    return g
