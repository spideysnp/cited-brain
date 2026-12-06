# edd

A personal second brain built as an ICM workspace: folder structure is the agent architecture. The owner talks; an agent captures the words raw, then sorts each fact into a linked markdown note.

## Use
- Open this folder in Claude Code. `CLAUDE.md` points to `AGENTS.md`.
- For a local model, give its file-reading harness `AGENTS.md` first. Each contract is short to suit small context windows.
- Say things. The agent runs `stages/01_capture`. Say "sort" and it runs `stages/02_sort`.
- Say "sync" after reading a sort report. The agent runs `stages/03_sync`.
- Ask anything. The agent tries the shelf indexes first, then `_tools/retrieve.py`.

## Graph setup on a Mac (once)
Run from Terminal, one line at a time:
1. `brew install uv ollama gitleaks`
2. `brew services start ollama`, then `ollama pull qwen2.5:7b` and `ollama pull nomic-embed-text`, then `ollama create edd-qwen2.5:7b -f _graph.Modelfile` (the same model with a 16k context; the 4096 default cuts extraction short)
3. `cd ~/Documents/sandbox/edd` (unzip edd.zip into `~/Documents/sandbox/`)
4. `git init` (skip if it is already a repo), then `git config core.hooksPath .githooks`
5. `uv sync` creates `.venv/` with Python 3.12 and the pinned packages from `uv.lock`
6. Optional: `mkdir -p _graph && cp _graph.env.example _graph/.env` to change models

## Run
- `uv run python -I _tools/sync.py --dry-run` prints each episode; check them first
- `uv run python -I _tools/sync.py` loads them; a 21-fact capture took 217 s on a 16 GB M3 (2026-12-06)
- `uv run python -I _tools/gate.py` must print no "missing" lines
- `uv run python -I _tools/retrieve.py ask "where do I lift"`
- If sync fails with a response_format error: set `EDD_OUTPUT_MODE=json_object` in `_graph/.env`

## How the code works
- `sync.py parse_capture`: finds every note line that links to the capture, then reads the note title for the subject. A `people/` or `areas/` line is about its note's title ("# Sam - ..." gives Sam). A `topics/` line is about the owner, tagged with the topic. Related links are dropped; Open items are flagged. `now X (previously Y)` splits into `fact` and `previously`, so Graphiti can end the old edge.
- `sync.py clean`: strips the `- [stated]` tag and the capture link, keeps the text of other links, and writes "the owner" as "owner" so one entity forms.
- `sync.py build_episode`: wraps the facts in JSON with `speaker: owner`, the capture path and date. Nothing is added that a note line did not say.
- `retrieve.py rank`: keeps search order (relevance), drops repeated facts, puts ended facts after current ones, and caps at 10.

Telemetry: Graphiti reports usage by default; `_tools/edd_graph.py` forces it off. Relate showed no telemetry in a scan of its package.

- Draw the link graph: `python -I _tools/links.py --graph graph.jsonl`, then `python -I _tools/viz.py graph.jsonl`.

## Privacy
`_private/` is gitignored. Passwords, API keys, ID numbers and card numbers are never stored (see `_shared/rules.md`). The gitleaks hook scans every commit. Push only when the owner says so, and check again before pushing to a public remote.

## Contributing
- [CONTRIBUTING.md](CONTRIBUTING.md): branches, checks before a commit, issues.
- Commit messages follow Conventional Commits; the rules are in [AGENTS.md](AGENTS.md#commits-and-code).
- Issues use the forms in `.github/ISSUE_TEMPLATE/` (bug, idea). Never paste captures or personal details into one.

## Credit and licence
edd has no licence of its own yet.

Structure follows [icm-architect](https://github.com/RinDig/icm-architect) (MIT) and the Interpretable Context Methodology, arXiv:2603.16021. `_tools/index.py`, `links.py` and `viz.py` come from that repo unmodified; licence in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
