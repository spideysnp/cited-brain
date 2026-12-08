# 02_sort - file captures into notes

One job: move every fact in each new capture into the note that owns it.

## Inputs
- Working (this run): `../01_capture/output/_index.md`, then each capture listed there with `status: new`
- Reference (every run): `../../_shared/rules.md`
- Reference (every run): `../../areas/_index.md`
- Reference (every run): `../../people/_index.md`
- Reference (every run): `../../topics/_index.md`
- Example (optional): `examples/example.md`

Do NOT load: sorted captures, notes the indexes do not point to for this capture, `_private/` unless the capture lives there.

## Process
1. If no capture has `status: new`, stop and say so.
2. For each new capture, split the text into single facts.
3. Pick the home note for each fact using rules.md. Find it in the shelf index. If none exists, copy the matching file from `../../_templates/` to the shelf and fill the header.
4. Append the fact line to the home note's Facts section, citing the capture by relative path.
5. If a fact already exists in another note, link to it and do not copy it.
6. If no shelf fits, put the fact in `output/sort-report.md` under "Needs the owner" and ask.
7. Set the capture's `status: sorted`. Edit nothing else in the capture.
8. Write `output/sort-report.md`: one line per fact, `fact -> note`.
9. Run `uv run python -I _tools/index.py areas people topics stages/01_capture/output`, then `uv run python -I _tools/links.py`. Fix any broken link before the check.

## Outputs
- edited or new notes -> `../../areas/`, `../../people/`, `../../topics/`
- `sort-report.md` -> `output/`

## Check
A person reads `output/sort-report.md` (one screen) and corrects any misfiled fact in place. The next sort reads whatever the notes say now.
