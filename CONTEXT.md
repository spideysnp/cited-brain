# cited-brain - the pipeline

The flow in one line: say it, capture it, sort it, sync it, read it back from the shelves.

| Stage | Job |
|---|---|
| `01_capture` | save the owner's words raw |
| `02_sort` | file each fact into a note |
| `03_sync` | load sorted captures into the graph for retrieval |

Each stage's own `CONTEXT.md` holds its inputs, outputs and check.

Factory (stable, every run): `_shared/rules.md`, `_shared/graph-schema.md`, `_templates/`
Product (new each run): `stages/01_capture/output/`, the notes in `areas/`, `people/`, `topics/`, and `_graph/cited-brain.rl`

Status is whatever exists. A capture is sorted when its frontmatter says `status: sorted`, and synced when `_tools/gate.py` passes. The shelves are the product; the captures are the evidence; the graph is an index that can be rebuilt.
