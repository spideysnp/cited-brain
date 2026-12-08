# cited-brain

A second brain in plain markdown, with a local graph that traces every answer back to the words it came from.

![Python 3.12](https://img.shields.io/badge/python-3.12-0b6a9e)
![Packaged with uv](https://img.shields.io/badge/packaging-uv-0e3a4a)
![Model qwen2.5:7b on Ollama](https://img.shields.io/badge/model-qwen2.5%3A7b%20on%20Ollama-4f9f45)
![Graph Graphiti 0.32.1 on Relate 1.0.1](https://img.shields.io/badge/graph-Graphiti%200.32.1%20on%20Relate%201.0.1-6f42c1)
![Telemetry off](https://img.shields.io/badge/telemetry-off-555555)
[![License MIT](https://img.shields.io/badge/license-MIT-7fcff5)](LICENSE)

cited-brain is the owner's second brain. The owner talks; an agent saves the words verbatim as a capture, then files each fact as one line in a linked markdown note that cites the capture. A local graph indexes the notes for questions that span people, areas and time: Graphiti extracts entities and facts with a 7B model in Ollama and stores them in one file through [Relate](https://github.com/relatedb/relate), an experimental Neo4j Labs embedded graph database. Every graph fact points to its episode, and every episode to its capture, so each answer traces to what the owner said. The files are canonical. The graph can be deleted and rebuilt at any time, and nothing leaves the machine.

**Status:** the first measured sync, on a 21-fact sample capture, kept 15 facts right, 2 wrong and 4 missing. On 10 test questions, `retrieve.py ask` answered 5 fully against 10 for the shelf indexes. See [Status](#status).

Version 0.1.0, personal prototype. This repository holds the engine and one sample capture; keep your own notes in a private copy, as [Your notes](#your-notes) shows.

## Quickstart

Requirements:

- macOS on Apple silicon, tested on a 16 GB M3. Ollama runs natively: inside Docker on a Mac it cannot use the GPU.
- [Homebrew](https://brew.sh), [uv](https://docs.astral.sh/uv/) (uv installs Python 3.12 if the machine lacks it), [Ollama](https://ollama.com), and [gitleaks](https://github.com/gitleaks/gitleaks) 8.19 or later
- No Neo4j server, Docker or Java: Relate runs inside Python and keeps the graph in `_graph/cited-brain.rl`

```bash
brew install uv ollama gitleaks
brew services start ollama
ollama pull qwen2.5:7b
ollama pull nomic-embed-text
git clone https://github.com/spideysnp/cited-brain.git
cd cited-brain
ollama create cited-brain-qwen2.5:7b -f _graph.Modelfile
git config core.hooksPath .githooks
uv sync
uv run python -I _tools/sync.py --dry-run
```

`ollama create` builds `cited-brain-qwen2.5:7b`, the same model with a 16k context; at Ollama's default 4096 tokens, extraction answers get cut off. `core.hooksPath` turns on the secret scan for every commit. `uv sync` creates `.venv/` with the versions pinned in `uv.lock`. The dry run prints each episode without touching the graph. To change models, `mkdir -p _graph && cp _graph.env.example _graph/.env` and edit the copy.

The clone URL and `cd cited-brain` assume the GitHub repository is named `spideysnp/cited-brain`.

### After the rename from edd

A checkout that predates the rename from `edd` needs a new model name and a fresh graph, because the group id changed:

```bash
ollama create cited-brain-qwen2.5:7b -f _graph.Modelfile
uv sync
rm -f _graph/cited-brain.rl && uv run python -I _tools/sync.py
uv run python -I _tools/gate.py
uv run python -I _tools/retrieve.py entity "Simon Petrikov"   # prints facts with capture paths
```

## Your notes

This repository is public, so it holds no one's real notes. Keep your captures and notes in a private copy that shares this history, so engine updates still merge. Do not use the Fork button: a fork of a public repository cannot be private.

```bash
gh repo create cited-brain-notes --private
git clone --bare https://github.com/spideysnp/cited-brain.git
git -C cited-brain.git push --mirror https://github.com/YOU/cited-brain-notes.git
rm -rf cited-brain.git
git clone https://github.com/YOU/cited-brain-notes.git
cd cited-brain-notes
git remote add engine https://github.com/spideysnp/cited-brain.git
```

Replace `YOU` with your GitHub user. Pull engine updates with `git pull engine main`, and never push the private copy to `engine`. To drop the sample from your graph, delete `topics/adventure-time.md` and its capture, run `uv run python -I _tools/index.py topics stages/01_capture/output`, then rebuild.

## Use

Open the folder in Claude Code; `CLAUDE.md` points to `AGENTS.md`. For a local model, give its file-reading harness `AGENTS.md` first. Each stage contract is short to suit small context windows.

| The owner | Stage | Result |
|---|---|---|
| states a fact, plan, decision, preference or idea | [01_capture](stages/01_capture/CONTEXT.md) | one capture file, verbatim, `status: new` |
| says "sort" | [02_sort](stages/02_sort/CONTEXT.md) | each fact filed into its note; `sort-report.md` to read |
| says "sync" | [03_sync](stages/03_sync/CONTEXT.md) | sorted captures loaded into the graph; `gate.py` checks |
| asks about themselves | shelf indexes, then `retrieve.py` | an answer that cites captures |
| says "private" | `_private/` | capture and notes never committed and never synced |

## How it works

```mermaid
flowchart LR
    owner["Owner"] -->|"says"| capture["01_capture<br/>verbatim capture"]
    capture -->|"sort"| notes["02_sort<br/>areas/ people/ topics/<br/>one cited line per fact"]
    capture -.->|"owner says private"| private["_private/<br/>gitignored, never synced"]
    notes -->|"sync.py"| episode["03_sync<br/>one JSON episode per capture"]
    episode --> graphiti["Graphiti"]
    graphiti <-->|"extract and embed"| ollama["Ollama<br/>cited-brain-qwen2.5:7b<br/>nomic-embed-text"]
    graphiti -->|"Cypher"| relate[("_graph/cited-brain.rl<br/>Relate by Neo4j")]
    relate -->|"retrieve.py"| answer["Answer<br/>fact, episode, capture"]
    notes -->|"shelf _index.md"| answer
```

1. **Capture.** The agent copies `_templates/capture.md` to `stages/01_capture/output/YYYY-MM-DD-HHMM-slug.md` and pastes the owner's words verbatim. Captures are never edited; sort only changes `status: new` to `status: sorted`.
2. **Sort.** The agent splits each capture into single facts and appends each to its home note as `- [stated] fact ([capture](relative path))`, following [_shared/rules.md](_shared/rules.md). The owner reads `sort-report.md`; that read is the review gate before sync.
3. **Sync.** `sync.py` collects the note lines that cite each sorted capture and builds one JSON episode, named by the capture path. Graphiti extracts entities and facts with the local model, embeds them, and writes them to the Relate file. `gate.py` checks that every cited capture has exactly one episode.
4. **Answer.** The agent reads the shelf indexes first. For a question across people, areas or time, it runs `retrieve.py`; each result ends with the capture paths behind the fact, and the agent answers from the notes that cite those captures.

### Graph schema

Types are closed and few, since a 7B model picks well from a short list. [_shared/graph-schema.md](_shared/graph-schema.md) holds the contract; `_tools/schema.py` holds the same types as code.

| Entity type | Holds |
|---|---|
| `Person` | a human the owner mentions; the owner is the Person named `owner` |
| `Area` | an ongoing involvement with a goal, status or deadline |
| `Topic` | a stable domain of the owner's life |
| `Organization` | a school, employer, club or company |

| Edge type | Connects |
|---|---|
| `KNOWS` | Person to Person |
| `INVOLVED_IN` | Person to Area |
| `AFFILIATED_WITH` | Person to Organization |
| `PART_OF` | Area to Area or Organization |
| `CONCERNS` | Area to Topic |

Anything else stays a plain entity with a free-form relation name.

### Sync logic

- `parse_capture` finds every note line that links to the capture and reads the note title for the subject. A `people/` or `areas/` line is about its note's title ("# Sam - ..." gives Sam). A `topics/` line is about the owner, tagged with the topic. Related links are dropped; Open items are flagged. `now X (previously Y)` splits into `fact` and `previously`, so Graphiti can end the old edge.
- `clean` strips the `- [stated]` tag and the capture link, keeps the text of other links, and writes "the owner" as "owner" so one entity forms.
- `build_episode` wraps the facts in JSON with `speaker: owner`, the capture path and the date. Nothing is added that a note line did not say.
- `EXTRACTION_RULES` goes into every Graphiti extraction prompt: English only, names spelled as in the episode.
- `retrieve.py rank` keeps search order (relevance), drops repeated facts, puts ended facts after current ones, and caps at 10.

### Tools

| Script | Job |
|---|---|
| `sync.py` | One episode per sorted capture, added oldest first; `--dry-run` prints the episodes |
| `gate.py` | Checks one episode per cited sorted capture, and nothing else in the graph |
| `retrieve.py` | Four fixed queries that never write facts: `ask`, `entity`, `history`, `provenance`. No model-written Cypher |
| `cited_brain_graph.py` | Paths, Chicago time, the Ollama and Relate connection, telemetry off |
| `schema.py` | Graph types as Pydantic models |
| `index.py` | Writes `_index.md` for a folder |
| `links.py` | Reports broken links; `--graph FILE` writes the link graph |
| `viz.py` | Draws a `links.py` graph as `viz.html` |

## Status

### Extraction

One sample capture of 21 Adventure Time facts, written by Claude at the owner's request, synced on 2026-12-06 on a 16 GB M3.

| Measure | First sync | After the fix |
|---|---|---|
| Entities | 13 | 24 |
| Fact edges | 1, in Chinese | 19, in English |
| Facts right, wrong, missing | 1, 0, 20 | 15, 2, 4 |
| Time | 443 s | 217 s |
| `gate.py` | pass | pass |

The facts row scores the 21 source facts, not edges. One fact can become more than one edge, so the 19 edges exceed the 17 facts judged right or wrong.

Ollama served `qwen2.5:7b` with a 4096-token context. Graphiti's prompts run about 2,500 tokens and allow 16,384-token answers, so one answer filled the window and Ollama discarded the instructions. The fix: `_graph.Modelfile` sets a 16k context, `CITED_BRAIN_LLM_MAX_TOKENS` caps each answer at 4096, and `EXTRACTION_RULES` asks for English.

### Questions

Handoff step 10 compares the shelf indexes with `retrieve.py ask`. Claude asked 10 test questions on the sample; [questions.md](stages/03_sync/output/questions.md) holds each one with ranks.

| Type | Shelf indexes | `retrieve.py ask` |
|---|---|---|
| 5 lookups | 5 of 5 | 2 yes, 1 partial, 2 no |
| 5 two-hop | 5 of 5 | 3 yes, 1 partial, 1 no |

Every graph miss traces to extraction: a fact never extracted, or a false fact ranked first. With one note, the index route equals reading that note and cannot lose. The graph earns its keep only on two-hop questions whose facts sit in different notes, which needs the owner's own captures across `people/`, `areas/` and `topics/`.

### Known limits

- One sample capture and one run. The numbers describe this model on this capture, not a rate.
- The 7B extractor drops and garbles facts, and relation names are free-form (one came back as `VOCIE_DUBS`). The files stay the answer.
- `sync.py` treats every `topics/` line as a fact about the owner. That fits the owner's notes and misfits non-personal notes such as the sample.
- A note edit reaches the graph only on the next rebuild.
- Edge invalidation on `now X (previously Y)` is untested.
- Private captures never reach the graph.
- Relate 1.0 was released in November 2026. Versions stay pinned; expect API changes before 2.0. The fallback is a Neo4j 5.26 or later server through Graphiti's Neo4j driver.

## Usage

```bash
uv run python -I _tools/sync.py --dry-run                     # print episodes, write nothing
uv run python -I _tools/sync.py                               # load new sorted captures
uv run python -I _tools/gate.py                               # exit 0 when counts match
uv run python -I _tools/retrieve.py ask "who voices the Ice King"
uv run python -I _tools/retrieve.py entity "Simon Petrikov"
uv run python -I _tools/retrieve.py history "Simon Petrikov"
uv run python -I _tools/retrieve.py provenance <edge id>     # the id ends each result line
```

Rebuild after a batch of note corrections. Nothing is lost:

```bash
rm _graph/cited-brain.rl
uv run python -I _tools/sync.py
uv run python -I _tools/gate.py
```

Draw the link graph of the notes:

```bash
uv run python -I _tools/links.py --graph graph.jsonl
uv run python -I _tools/viz.py graph.jsonl
```

If sync fails with a `response_format` error, set `CITED_BRAIN_OUTPUT_MODE=json_object` in `_graph/.env`.

## Reference

<details>
<summary><strong>Exit codes</strong></summary>

| Script | 0 | 1 | 2 |
|---|---|---|---|
| `sync.py` | every capture synced | a capture failed; `sync-report.md` lists it and the next run retries | |
| `gate.py` | counts match | a missing, orphan or doubled episode, or no graph | |
| `retrieve.py` | done | no graph yet, or no edge with that id | wrong arguments |
| `links.py` | no broken links | broken links listed | |

`retrieve.py entity` and `history` print "no entity named ..." and exit 0 when nothing matches. Apart from a missing graph, only an unknown `provenance` id exits 1.

</details>

<details>
<summary><strong>Configuration</strong></summary>

`_graph/.env` is optional and gitignored; copy [`_graph.env.example`](_graph.env.example). Every value has a default in `_tools/cited_brain_graph.py`.

| Variable | Default | Purpose |
|---|---|---|
| `CITED_BRAIN_LLM_URL` | `http://localhost:11434/v1` | Ollama's OpenAI-compatible endpoint |
| `CITED_BRAIN_LLM_MODEL` | `cited-brain-qwen2.5:7b` | extraction model, built from `_graph.Modelfile` |
| `CITED_BRAIN_LLM_MAX_TOKENS` | `4096` | cap per answer, so a runaway answer cannot fill the context |
| `CITED_BRAIN_EMBED_MODEL` | `nomic-embed-text` | embedding model |
| `CITED_BRAIN_EMBED_DIM` | `768` | embedding size |
| `CITED_BRAIN_OUTPUT_MODE` | `json_schema` | constrained decoding; `json_object` only if Ollama refuses it |

The time zone (America/Chicago) and the graph partition (`cited-brain`) live in code. Graphiti telemetry is forced off in code and has no switch.

</details>

<details>
<summary><strong>Episode body</strong></summary>

| Field | Content |
|---|---|
| `speaker` | always `owner` |
| `capture` | capture path relative to the workspace; also the episode name |
| `captured` | capture date, from the file name |
| `facts[].about`, `about_type` | the note's subject and type: `owner` and `Person` for a topic line |
| `facts[].topic` | the topic note's title, on topic lines |
| `facts[].note` | the note path the fact lives in |
| `facts[].fact` | the cleaned fact text |
| `facts[].previously` | the old value, when the line reads `now X (previously Y)` |
| `facts[].open_item` | `true` for a line under Open items |

</details>

## Privacy and telemetry

- `_private/` is gitignored. Private captures and notes are never committed and never synced, and public notes never link into them.
- Passwords, API keys, ID numbers, and card or bank account numbers are never stored ([_shared/rules.md](_shared/rules.md)).
- The gitleaks pre-commit hook scans every commit. Never pass `--no-verify`.
- Both models run in local Ollama. Graphiti reports usage by default; `_tools/cited_brain_graph.py` forces it off before Graphiti loads. Relate showed no telemetry in a scan of its package.
- This repository is public. Real captures and notes belong in a private copy ([Your notes](#your-notes)).
- Commits use the GitHub noreply email. Push only when the owner says so.
- Report a security problem through [SECURITY.md](SECURITY.md), not a public issue.

## Project layout

```text
.githooks/                 gitleaks pre-commit hook
.github/ISSUE_TEMPLATE/    bug and idea issue forms
_graph/                    gitignored: the graph file cited-brain.rl and .env
_private/                  gitignored: private captures and notes
_shared/                   rules.md (filing, privacy), graph-schema.md (types, sync contract)
_templates/                blank capture, area, person and topic notes
_tools/                    Python tools
areas/ people/ topics/     the shelves: involvements, people, domains
stages/01_capture/         contract; output/ holds the captures
stages/02_sort/            contract, example, output/sort-report.md
stages/03_sync/            contract; output/ holds sync-report.md and questions.md
```

| Root file | Role |
|---|---|
| `AGENTS.md` | Agent map, routing table, commit rules |
| `CLAUDE.md` | One-line pointer to `AGENTS.md` |
| `CONTEXT.md` | The pipeline in one table |
| `_graph.Modelfile` | Builds `cited-brain-qwen2.5:7b` with a 16k context |
| `_graph.env.example` | Model and endpoint settings |
| `pyproject.toml`, `uv.lock` | Pinned environment |

## Development

```bash
uv sync
uv run python -I _tools/links.py
uv run python -I _tools/sync.py --dry-run
uv run python -I _tools/gate.py
```

No test suite or CI exists yet. pytest arrives with the first test: `uv add --dev pytest`.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md) before a change. Commit messages follow Conventional Commits; the rules sit in [AGENTS.md](AGENTS.md#commits-and-code). Issues use the bug and idea forms in `.github/ISSUE_TEMPLATE/`. Never paste captures, notes or personal details into an issue. Report security problems through [SECURITY.md](SECURITY.md), not through public issues.

## Credit

Structure follows [icm-architect](https://github.com/RinDig/icm-architect) (MIT) and the Interpretable Context Methodology, arXiv:2603.16021. `_tools/index.py`, `links.py` and `viz.py` come from that repo unmodified; their license sits in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## License

MIT. See [LICENSE](LICENSE).
