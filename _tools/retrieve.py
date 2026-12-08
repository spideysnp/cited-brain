#!/usr/bin/env python3
"""Retrieval over the cited-brain graph that never writes facts. Four fixed queries; no free-form Cypher.

    uv run python -I _tools/retrieve.py ask "what is my job search status"
    uv run python -I _tools/retrieve.py entity sam
    uv run python -I _tools/retrieve.py history sam
    uv run python -I _tools/retrieve.py provenance <edge uuid>

Every result line ends with the capture paths behind it. The agent then opens the notes
that cite those captures and answers from the files. The graph points; the files prove.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cited_brain_graph as eg  # noqa: E402

LIMIT = 10  # about 10 facts keeps one retrieval inside the 8,000 token load budget

# The only Cypher this file runs. Read-only, parameterized, one entity by case-insensitive exact name.
FIND_ENTITY = (
    "MATCH (n:Entity) WHERE n.group_id = $group_id AND toLower(n.name) = toLower($name) "
    "RETURN n.uuid AS uuid, n.name AS name, n.summary AS summary LIMIT 1"
)


# ---------------------------------------------------------------- ranking
def rank(edges, query=None):
    """Search order is relevance, so keep it. Then: drop repeated facts, put ended facts
    after current ones (stable sort keeps relevance inside each group), cap at LIMIT."""
    seen, unique = set(), []
    for e in edges:
        key = e.fact.strip().lower()
        if key not in seen:
            seen.add(key)
            unique.append(e)
    return sorted(unique, key=lambda e: e.invalid_at is not None)[:LIMIT]
# ---------------------------------------------------------------- end ranking


async def captures_of(driver, edge):
    from graphiti_core.nodes import EpisodicNode

    if not edge.episodes:
        return []
    return sorted(e.name for e in await EpisodicNode.get_by_uuids(driver, edge.episodes))


async def show(driver, edges):
    for e in edges:
        when = f"{e.valid_at:%Y-%m-%d}" if e.valid_at else "?"
        state = f" -> ended {e.invalid_at:%Y-%m-%d}" if e.invalid_at else ""
        caps = ", ".join(await captures_of(driver, e)) or "no capture"
        print(f"- [{e.name}] {e.fact} ({when}{state}) [{caps}] id={e.uuid}")


async def find_entity(driver, name):
    records, _, _ = await driver.execute_query(FIND_ENTITY, group_id=eg.GROUP_ID, name=name)
    return records[0] if records else None


async def entity_edges(driver, name):
    from graphiti_core.edges import EntityEdge

    node = await find_entity(driver, name)
    if node is None:
        print(f"no entity named {name!r}")
        return None, []
    return node, await EntityEdge.get_by_node_uuid(driver, node["uuid"])


async def ask(g, question):
    """Hybrid search: vectors plus full text, fused. Needs the embedder."""
    await show(g.driver, rank(await g.search(question, group_ids=[eg.GROUP_ID], num_results=LIMIT * 2), question))


async def entity(driver, name):
    """Current facts touching one entity."""
    node, edges = await entity_edges(driver, name)
    if node:
        summary = " ".join((node["summary"] or "").split())[:200]   # one line, never a wall of text
        print(f"# {node['name']}: {summary}")
        await show(driver, rank([e for e in edges if e.invalid_at is None]))


async def history(driver, name):
    """Every fact touching one entity, ended ones included, oldest first."""
    node, edges = await entity_edges(driver, name)
    if node:
        print(f"# {node['name']} - history")
        await show(driver, sorted(edges, key=lambda e: (e.valid_at is None, e.valid_at)))


async def provenance(driver, edge_uuid):
    """Which captures produced one fact, and which note lines cite them."""
    from graphiti_core.edges import EntityEdge
    from graphiti_core.errors import EdgeNotFoundError

    try:
        edge = await EntityEdge.get_by_uuid(driver, edge_uuid)
    except EdgeNotFoundError:
        print("no edge with that id")
        return 1
    print(f"fact: {edge.fact}")
    for cap in await captures_of(driver, edge):
        print(f"capture: {cap}")
        for note, line in eg.citing_lines(cap):
            print(f"  {note}: {line}")


async def main(argv):
    if len(argv) != 2 or argv[0] not in ("ask", "entity", "history", "provenance"):
        print(__doc__)
        return 2
    if not eg.GRAPH_FILE.exists():
        print("no graph yet; run sync first")
        return 1
    cmd, arg = argv
    if cmd == "ask":
        g = await eg.connect()
        try:
            await ask(g, arg)
        finally:
            await g.close()
        return 0
    driver = await eg.open_driver()
    try:
        code = await {"entity": entity, "history": history, "provenance": provenance}[cmd](driver, arg)
    finally:
        await driver.close()
    return code or 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main(sys.argv[1:])))
