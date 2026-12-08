# 03_sync - load sorted captures into the graph

One job: give every sorted capture one Graphiti episode, so retrieve.py can find it.

## Inputs
- Working (this run): captures in `../01_capture/output/` with `status: sorted`
- Working (this run): the note lines in `areas/`, `people/`, `topics/` that cite those captures
- Reference (every run): `../../_shared/graph-schema.md`

Do NOT load: `_private/`, any note in full, the graph file. Scripts do the reading.

## Process
1. Run only after the owner has read the latest `../02_sort/output/sort-report.md`.
2. Check Ollama is running: `ollama list` shows the models in `_graph/.env`, or the defaults `cited-brain-qwen2.5:7b` and `nomic-embed-text`. If not, stop and say so.
3. From the workspace root, run `uv run python -I _tools/sync.py`. It skips captures already in the graph.
4. Run `uv run python -I _tools/gate.py`.
5. Reply with the last line of each script. Nothing else.

## Outputs
- new episodes, entities and edges -> `../../_graph/cited-brain.rl` (gitignored)
- `sync-report.md` -> `output/`: synced, skipped, failed

## Check
A script does it: `gate.py` exits 0 when every cited sorted capture has exactly one episode and no episode lacks a capture. A failed capture stays listed in `sync-report.md` and retries on the next run.

## Rebuild
Delete `../../_graph/cited-brain.rl` and rerun step 3. Do this after any batch of note corrections. Nothing is lost.
