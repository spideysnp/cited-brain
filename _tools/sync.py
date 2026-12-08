#!/usr/bin/env python3
"""03_sync: turn each sorted capture into one Graphiti episode.

    uv run python -I _tools/sync.py            sync every sorted capture not yet in the graph
    uv run python -I _tools/sync.py --dry-run  print the episodes, write nothing

Contract: _shared/graph-schema.md. Plumbing below is fixed by that contract.
parse_capture and build_episode turn one capture into the JSON episode (see README for the logic).
"""
import asyncio
import json
import re
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cited_brain_graph as eg  # noqa: E402  (sets telemetry off before Graphiti loads)
from schema import EDGE_TYPE_MAP, EDGE_TYPES, ENTITY_TYPES  # noqa: E402


# ---------------------------------------------------------------- capture -> episode
SHELF_TYPE = {"people": "Person", "areas": "Area", "topics": "Topic"}
LINK = re.compile(r"\s*\(?\[([^\]]*)\]\([^)]*\)\)?")      # ([capture](path)) or [title](path)
TAG = re.compile(r"^-\s*(\[[a-z]+\]\s*)?")                    # leading "- [stated] "
NOW_PREV = re.compile(r"^now (?P<now>.+?) \(previously (?P<prev>.+)\)$", re.I)
OWNER = re.compile(r"\bthe owner\b", re.I)                    # "the owner's" -> "owner's"

# Added to every Graphiti extraction prompt. qwen2.5 wrote facts in Chinese on the first real sync.
EXTRACTION_RULES = (
    "Write every entity name, summary and fact in English. "
    "Spell names exactly as the episode spells them."
)


def note_meta(note_rel):
    """Title subject and section for every line of one note: (subject, type, {line: section})."""
    text = (eg.ROOT / note_rel).read_text(encoding="utf-8")
    subject, section, sections = None, None, {}
    for line in text.splitlines():
        if line.startswith("# ") and subject is None:
            subject = line[2:].split(" - ")[0].strip()          # "# Sam - gym spotter" -> "Sam"
        elif line.startswith("## "):
            section = line[3:].strip().lower()
        sections.setdefault(line.strip(), section)
    return subject or Path(note_rel).stem, SHELF_TYPE.get(note_rel.split("/")[0], "Entity"), sections


def clean(line):
    """'- [stated] spots the owner at the gym ([capture](...))' -> 'spots owner at the gym'."""
    keep = lambda m: "" if m.group(1) == "capture" else " " + m.group(1)   # keep [Sam](..) as Sam
    text = LINK.sub(keep, TAG.sub("", line)).strip().rstrip(".")
    return OWNER.sub("owner", text)


def parse_capture(path):
    """One capture -> the reviewed facts that cite it, each tied to the entity its note is about."""
    name = eg.rel(path)
    facts = []
    for note_rel, line in eg.citing_lines(name):
        subject, kind, sections = note_meta(note_rel)
        section = sections.get(line, "facts")
        if section not in ("facts", "open items"):
            continue                                            # a Related link is not a fact
        text = clean(line)
        if kind == "Topic":                                     # topic notes describe the owner
            fact = {"about": "owner", "about_type": "Person", "topic": subject}
        else:                                                   # people/areas notes describe their title
            fact = {"about": subject, "about_type": kind}
        fact |= {"note": note_rel, "fact": text}
        if section == "open items":
            fact["open_item"] = True
        m = NOW_PREV.match(text)
        if m:                                                   # rules.md rule 5: supersession
            fact["fact"], fact["previously"] = m["now"], m["prev"]
        facts.append(fact)
    if not facts:
        return None
    return {"capture": name, "captured": eg.capture_time(path).date().isoformat(), "facts": facts}


def build_episode(parsed):
    """Parsed capture -> the JSON string Graphiti reads. Everything here came from a note line."""
    return json.dumps({
        "speaker": "owner",
        "capture": parsed["capture"],
        "captured": parsed["captured"],
        "facts": parsed["facts"],
    }, ensure_ascii=False, indent=1)
# ---------------------------------------------------------------- end capture -> episode


async def existing_names(driver):
    from graphiti_core.nodes import EpisodicNode

    return {e.name for e in await EpisodicNode.get_by_group_ids(driver, [eg.GROUP_ID])}


def report(synced, already, skipped, failed):
    """Rewritten every run: it covers the latest run only. `already` counts captures in the graph before it."""
    eg.SYNC_OUT.mkdir(parents=True, exist_ok=True)
    lines = [f"# sync-report - {datetime.now(eg.TZ):%Y-%m-%d %H:%M}", "",
             f"synced {len(synced)}, already in graph {already}, skipped {len(skipped)}, failed {len(failed)}", ""]
    lines += ["## Synced"] + [f"- {n}" for n in synced] + [""]
    lines += ["## Skipped (no citing note lines)"] + [f"- {n}" for n in skipped] + [""]
    lines += ["## Failed (retried next run)"] + [f"- {n}: {err}" for n, err in failed]
    (eg.SYNC_OUT / "sync-report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


async def main(dry_run):
    from graphiti_core.nodes import EpisodeType

    g = None if dry_run else await eg.connect()
    try:
        return await run(g, dry_run, EpisodeType)
    finally:
        if g is not None:
            await g.close()                            # Relate must close before Python exits


async def run(g, dry_run, EpisodeType):
    done = set() if dry_run else await existing_names(g.driver)
    synced, skipped, failed = [], [], []
    already = 0
    for path in eg.sorted_captures():
        name = eg.rel(path)
        if name in done:                               # the capture path is the key
            already += 1
            continue
        try:
            parsed = parse_capture(path)
            if parsed is None:
                skipped.append(name)
                continue
            body = build_episode(parsed)
            json.loads(body)  # the body must be valid JSON before a model ever sees it
            if dry_run:
                print(f"== {name}\n{body}\n")
                continue
            await g.add_episode(                       # one at a time, oldest first
                name=name, episode_body=body, source=EpisodeType.json,
                source_description="cited-brain capture", reference_time=eg.capture_time(path),
                group_id=eg.GROUP_ID, entity_types=ENTITY_TYPES,
                edge_types=EDGE_TYPES, edge_type_map=EDGE_TYPE_MAP,
                custom_extraction_instructions=EXTRACTION_RULES,
            )
            synced.append(name)
        except Exception as err:  # log, keep going: a failure must be counted, never swallowed
            failed.append((name, f"{type(err).__name__}: {err}"))
    if not dry_run:
        report(synced, already, skipped, failed)
    print(f"synced {len(synced)}, already in graph {already}, skipped {len(skipped)}, failed {len(failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main("--dry-run" in sys.argv[1:])))
