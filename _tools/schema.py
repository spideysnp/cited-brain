"""cited-brain graph schema: the closed list of entity and edge types handed to Graphiti.

Mirrors _shared/graph-schema.md. Change both together; gate.py does not check drift.
"""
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
