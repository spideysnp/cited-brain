# 01_capture - write what the owner said

One job: save the owner's words as a raw file.

## Inputs
- Working (this run): the owner's message in the conversation
- Reference (every run): `../../_shared/rules.md`
- Reference (every run): `../../_templates/capture.md`

Do NOT load: any shelf, any earlier capture, `_private/` unless the owner said private.

## Process
1. Skip small talk, questions and requests. Capture statements of fact, plan, decision, preference, idea or event.
2. Copy `../../_templates/capture.md` to `output/YYYY-MM-DD-HHMM-short-slug.md`. If the owner said private, write it to `../../_private/captures/` with the same name.
3. Paste the owner's words verbatim under the heading. No summary, no cleanup. Drop anything that rules.md says never to store.
4. Set `captured` to today's date. Leave `status: new`.
5. Run `uv run python -I _tools/index.py stages/01_capture/output` from the workspace root.
6. Reply with the word "captured" and the file name. Nothing else.

## Outputs
- one capture file -> `output/`
- refreshed `output/_index.md`

## Check
A script does it: the new file must appear in `output/_index.md` after step 5. If it does not, fix the frontmatter and rerun.
