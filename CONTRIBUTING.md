# Contributing to cited-brain

cited-brain is a public repo with one maintainer. This guide is for anyone, human or agent, who proposes a change. Agents also follow [AGENTS.md](AGENTS.md).

## Before you start
- Set up once with [README.md](README.md), including `git config core.hooksPath .githooks` so every commit is scanned for secrets.
- Read [AGENTS.md](AGENTS.md) for where things live and [_shared/rules.md](_shared/rules.md) for what is never stored.
- Zero telemetry is a hard rule. Check any new dependency for telemetry before adding it, and switch it off in code the way `_tools/cited_brain_graph.py` does for Graphiti.

## What goes where
- This repo holds the engine and one sample capture. Real captures and notes belong in a private copy ([Your notes](README.md#your-notes)), never in a pull request here.
- Personal content enters only through the stages: `01_capture`, then `02_sort`, then `03_sync`. Captures are never edited.
- Code lives in `_tools/`. The graph types live in `_shared/graph-schema.md` and `_tools/schema.py`; change both together.
- `_tools/index.py`, `links.py` and `viz.py` are unmodified copies from icm-architect. If you change one, say so in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- Never commit `_private/`, `_graph/` or `.venv/`. `.gitignore` already keeps them out.

## Making a change
1. Branch from `main`: `git switch -c type/short-name`, for example `fix/sync-timeout`.
2. One logical change per commit. Commit messages follow [Commits and code](AGENTS.md#commits-and-code) in AGENTS.md.
3. Run the checks below.
4. Open a pull request against `main`. An agent pushes only when the owner says so.

## Checks before a commit
- `uv run python -I _tools/links.py` reports 0 broken links.
- After a change to sync or the schema: `uv run python -I _tools/sync.py --dry-run`, then rebuild the graph and run `sync.py` and `gate.py`.
- New logic gets a pytest test. pytest is not installed yet: run `uv add --dev pytest` with the first test.
- The gitleaks hook runs on every commit; never pass `--no-verify`. If it flags a capture by mistake, add the finding's fingerprint to `.gitleaksignore`, because captures are never edited.

## Issues
Use the forms under **New issue**. Never paste captures, notes, personal details or secrets into an issue. Paste the command, its error output and versions instead. Report a security problem through [SECURITY.md](SECURITY.md), not an issue.

## License
cited-brain is licensed under MIT; see [LICENSE](LICENSE). A contribution falls under the same license. Copied code keeps its own license, listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
