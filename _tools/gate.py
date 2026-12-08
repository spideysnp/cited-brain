#!/usr/bin/env python3
"""03_sync check: every sorted capture that notes cite has exactly one episode, and the graph holds nothing else.

    uv run python -I _tools/gate.py

Exit 0 when counts match. Exit 1 and list the differences otherwise.
"""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cited_brain_graph as eg  # noqa: E402


async def check(driver):
    from graphiti_core.nodes import EpisodicNode

    names = [eg.rel(p) for p in eg.sorted_captures()]
    uncited = [n for n in names if not eg.citing_lines(n)]
    want = {n for n in names if n not in uncited}
    episodes = [e.name for e in await EpisodicNode.get_by_group_ids(driver, [eg.GROUP_ID])]
    have = set(episodes)
    missing = sorted(want - have)
    orphan = sorted(have - want)
    doubled = sorted({n for n in episodes if episodes.count(n) > 1})
    print(f"cited captures {len(want)}, episodes {len(episodes)}, uncited (skipped by design) {len(uncited)}")
    for n in missing:
        print(f"  missing episode: {n}")
    for n in orphan:
        print(f"  episode without a sorted capture: {n}")
    for n in doubled:
        print(f"  capture synced twice: {n}")
    return 0 if not missing and not orphan and not doubled else 1


async def main():
    if not eg.GRAPH_FILE.exists():
        print(f"no graph at {eg.rel(eg.GRAPH_FILE)}; run sync first")
        return 1
    driver = await eg.open_driver()
    try:
        return await check(driver)
    finally:
        await driver.close()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
