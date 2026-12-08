# cited-brain

cited-brain is the owner's second brain. Everything the owner says is captured verbatim, then sorted into linked notes. Plain markdown; any agent can read it.

## Where things live

| Folder | What it holds |
|---|---|
| `stages/01_capture/` | raw captures, verbatim, one file each |
| `stages/02_sort/` | the step that files captures into notes |
| `areas/` | ongoing involvements: projects, courses, job search, goals |
| `people/` | one note per person |
| `topics/` | habits, tastes, knowledge, decisions, by domain |
| `_shared/rules.md` | filing rules and privacy |
| `_templates/` | blank notes; a new note is a copy |
| `stages/03_sync/` | the step that loads sorted captures into the graph |
| `_shared/graph-schema.md` | what the graph may hold, and the sync contract |
| `_tools/` | `index.py`, `links.py`, `viz.py`; graph: `sync.py`, `gate.py`, `retrieve.py` |
| `_graph/` | gitignored; the graph file and `.env`. Never read or edit by hand |
| `_private/` | gitignored; never pushed |
| `THIRD_PARTY_NOTICES.md` | source and license of copied code |

## Route by what just happened

| If | Go to | Then stop at |
|---|---|---|
| the owner states a fact, plan, decision, preference or idea | [01_capture](stages/01_capture/CONTEXT.md) | the capture file written |
| captures with `status: new` exist, or the owner says "sort" | [02_sort](stages/02_sort/CONTEXT.md) | the owner reads `sort-report.md` |
| the owner says "sync", or a sort report was just read | [03_sync](stages/03_sync/CONTEXT.md) | both scripts report |
| the owner asks about themselves | the three shelf `_index.md` files, then one note | the answer |
| that question spans people, areas or time, or the indexes did not answer it | `uv run python -I _tools/retrieve.py ask "<question>"`, then open the notes citing the captures it lists | the answer, citing captures |
| the owner asks why cited-brain believes something | `retrieve.py provenance <id>` | the capture and note lines |
| asked for status | `stages/01_capture/output/_index.md` | the count of `status: new` |

Shelf indexes: [areas](areas/_index.md), [people](people/_index.md), [topics](topics/_index.md).

## The one rule

Captures are never edited. Every note line cites the capture it came from. The graph points to files; answers come from the files.

Log every question the owner asks cited-brain, and whether the indexes or `retrieve.py` answered it, in `stages/03_sync/output/questions.md`. That log decides whether the graph earns its keep.

## Commits and code

Follow current open-source practice. Push only when the owner says so.

- Messages follow [Conventional Commits 1.0](https://www.conventionalcommits.org/en/v1.0.0/): `type(scope): subject`, imperative, at most 72 characters. The body says why. Types: `feat`, `fix`, `docs`, `refactor`, `test`, `chore`.
- One logical change per commit. Captures and notes (`docs(capture): ...`, `docs(sort): ...`) go apart from code.
- An AI-written commit ends with a `Co-Authored-By:` trailer naming the model.
- Never skip hooks (`--no-verify`). The gitleaks pre-commit hook scans every commit.
- New Python: match the existing untyped style in `_tools/`, a pytest test for new logic, dependencies pinned in `uv.lock`. Check any new dependency for telemetry first.
- Copied code keeps its license: record source, commit and license text in `THIRD_PARTY_NOTICES.md`.
