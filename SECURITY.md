# Security policy

## Supported versions

Only `main` receives fixes.

## Report a problem

Report privately through GitHub: on this repository open **Security**, then **Report a vulnerability**. Do not open a public issue.

Say what you ran, what happened and what you expected. Never include real captures, notes or secrets. cited-brain has one maintainer, so replies are best effort.

## In scope

- A path that commits or pushes `_private/`, `_graph/` or `.env`
- A secret that passes the gitleaks pre-commit hook
- A network call from `sync.py`, `gate.py` or `retrieve.py` to anything other than the local Ollama endpoint, including telemetry
- A tool that reads or writes outside the workspace
- Text in a capture or note that makes an agent or `retrieve.py` run commands or Cypher it should not

## Out of scope

- Wrong facts from the 7B extractor; see Known limits in the [README](README.md#known-limits)
- `viz.py` loading its libraries from jsDelivr, which its docstring states
- Problems inside Ollama, Graphiti or Relate; report those to their projects
