# Graph schema - the closed list of what the graph may hold

Status: DRAFT v2. Open questions resolved 2026-12-06: cleaned episode body, keep Organization, America/Chicago.
Targets graphiti-core[relate] 0.32.1 and relate-db 1.0.1. Field names below were checked against that version.

## Principles
1. Files are canonical. The graph is rebuilt from captures and can be deleted at any time.
2. One capture is one episode, keyed by the capture path (the episode name). The episode body is the reviewed fact lines that cite that capture, not the raw speech.
3. Types are closed. Anything Graphiti cannot type stays a plain `Entity` with a generic `RELATES_TO` edge. That is allowed and expected.
4. Fewer types beat precise types. A 7B extractor picks well from 4 entity types and 5 edge types; it picks badly from 20.

## Entity types (4)

| Type | Is | Attributes | Shelf |
|---|---|---|---|
| `Person` | a human the owner mentions | `relationship`: what they are to the owner | `people/` |
| `Area` | an ongoing involvement with a goal, status or deadline | `kind`, `status`, `deadline` | `areas/` |
| `Topic` | a stable domain of the owner's life | `domain` | `topics/` |
| `Organization` | a school, employer, club or company | `kind` | none |

- The owner is one `Person` node named `owner`. The episode must make the speaker explicit, or "I" becomes a new person each time.
- `Organization` has no shelf. Facts about one still file into the area or person note that mentions it.
- Graphiti reserves these node fields, so no type may use them: `uuid name group_id labels created_at name_embedding summary attributes`.

## Edge types (5)

| Edge | From -> To | Attribute | Example |
|---|---|---|---|
| `KNOWS` | Person -> Person | `relationship` | owner KNOWS sam (spotter) |
| `INVOLVED_IN` | Person -> Area | `role` | owner INVOLVED_IN job-search |
| `AFFILIATED_WITH` | Person -> Organization | `role` | owner AFFILIATED_WITH UH (student) |
| `PART_OF` | Area -> Area, Area -> Organization | none | cosc-3380 PART_OF uh-degree |
| `CONCERNS` | Area -> Topic | none | job-search CONCERNS data-engineering |

- Preferences, habits and opinions get no edge type. They become `RELATES_TO` edges whose `fact` text carries the meaning, e.g. "owner lifts Mon/Wed/Fri".
- Graphiti renames an edge that breaks its signature to `RELATES_TO`. Sync runs with `strict_edge_types=False`, so nothing is silently dropped.
- Time lives on edges, set by Graphiti: `valid_at`, `invalid_at`, `expired_at`. Do not add date attributes for supersession.

## Definitions (passed to `add_episode`)

`_tools/schema.py` holds this same code; sync imports it from there. Change both together.

```python
from typing import Literal
from pydantic import BaseModel, Field

class Person(BaseModel):
    """A human the owner mentions. The owner is the Person named 'owner'."""
    relationship: str | None = Field(None, description="what this person is to the owner, e.g. friend, professor, recruiter")

class Area(BaseModel):
    """An ongoing involvement with a goal, status or deadline: a course, project, job search, goal or purchase."""
    kind: Literal["course", "project", "job_search", "goal", "purchase", "other"] | None = None
    status: Literal["active", "done", "dropped"] | None = None
    deadline: str | None = Field(None, description="absolute date YYYY-MM-DD, only if stated")

class Topic(BaseModel):
    """A stable domain of the owner's life: food, fitness, tools, schedule, tastes."""
    domain: str | None = Field(None, description="one or two words")

class Organization(BaseModel):
    """A school, employer, club or company."""
    kind: Literal["school", "employer", "club", "company", "other"] | None = None

class KNOWS(BaseModel):
    """One person knows another."""
    relationship: str | None = None

class INVOLVED_IN(BaseModel):
    """A person takes part in an area."""
    role: str | None = None

class AFFILIATED_WITH(BaseModel):
    """A person belongs to or works for an organization."""
    role: str | None = None

class PART_OF(BaseModel):
    """An area sits inside a larger area or an organization."""

class CONCERNS(BaseModel):
    """An area falls under a topic."""

ENTITY_TYPES = {"Person": Person, "Area": Area, "Topic": Topic, "Organization": Organization}
EDGE_TYPES = {"KNOWS": KNOWS, "INVOLVED_IN": INVOLVED_IN, "AFFILIATED_WITH": AFFILIATED_WITH,
              "PART_OF": PART_OF, "CONCERNS": CONCERNS}
EDGE_TYPE_MAP = {
    ("Person", "Person"): ["KNOWS"],
    ("Person", "Area"): ["INVOLVED_IN"],
    ("Person", "Organization"): ["AFFILIATED_WITH"],
    ("Area", "Area"): ["PART_OF"],
    ("Area", "Organization"): ["PART_OF"],
    ("Area", "Topic"): ["CONCERNS"],
}
```

## Sync contract (what `03_sync` guarantees)

| Field | Value | Why |
|---|---|---|
| input | captures in `stages/01_capture/output/` with `status: sorted`, plus every note line in `areas/ people/ topics/` that cites that capture | sort is the review gate |
| never | `_private/`, `_index.md`, note lines with no capture citation | privacy; provenance |
| episode `name` | capture path relative to `cited-brain/` | the provenance key |
| idempotency | sync skips a capture whose path is already an episode name | Graphiti's `uuid` argument loads an existing episode, so it cannot set a new one |
| `group_id` | `cited-brain` | one partition |
| `reference_time` | the `YYYY-MM-DD-HHMM` in the file name, America/Chicago | event time, not sync time |
| `source_description` | `cited-brain capture` | |
| order | ascending by file name, one `await` at a time | Graphiti requires sequential episodes |
| `source` | `EpisodeType.json` | structured input for a 7B model |
| extractor | `cited-brain-qwen2.5:7b` from `_graph.Modelfile`: 16k context; answers capped at 4096 tokens | at Ollama's default 4096 context, answers were cut off |
| `custom_extraction_instructions` | `EXTRACTION_RULES` in `sync.py`: English only, names spelled as in the episode | qwen2.5 wrote a fact in Chinese on the first sync |
| `episode_body` | **the owner's design**, within the rules below | |
| on failure | log the path and error to `stages/03_sync/output/sync-report.md`, continue | next run retries it |
| check | sorted capture count equals episode count in group `cited-brain` | `gate.py` |

## Episode body rules
The exact JSON shape is the owner's. It must:
1. Name the capture path and the `captured` date.
2. Hold one entry per fact line, each with the fact text and the note path it lives in.
3. Write the owner as `owner`, never "I".
4. Contain nothing that is absent from the cited note lines.

A capture with zero citing lines is skipped and listed in `sync-report.md` under "Skipped (no citing note lines)".

Rebuild: delete `_graph/cited-brain.rl`, rerun sync. Nothing is lost, and a rebuild picks up every note correction made since the last one.

## Dropped from the earlier plan
- `relates:` in templates and `aliases:` on person. Sync reads fact lines only, so note frontmatter never reaches the graph. Graphiti's own entity resolution replaces aliases.
- Line hashes and fact IDs. The capture path, stored as the episode name, replaces them.

## Known limits
- A note edit after sync reaches the graph only on the next rebuild. Rebuild after any batch of corrections.
- Rule 5 rewrites a superseded line as `now X (previously Y)`. On rebuild, the old capture loses that line, so the graph sees the change once, in the newer episode.
- Sort quality caps graph quality. The owner's read of `sort-report.md` is the only check before sync.
- The 7B extractor drops and garbles facts. First measured run (21 facts, 2026-12-06): 15 right, 2 wrong edges, 4 missing; edge names are free-form (one came back misspelled as `VOCIE_DUBS`). The files stay the answer; check new facts with `retrieve.py entity` after a sync.
