# Filing rules - where a fact goes and what never gets stored

## Choosing a shelf
- `areas/`: an ongoing involvement with a goal, status or deadline (a course, a project, a job search, a purchase).
- `people/`: one note per human the owner mentions more than in passing.
- `topics/`: everything stable about the owner by domain (food, schedule, tools, tastes, decisions).
- No fit: ask the owner. Never create a misc folder.

## Writing a fact
1. One home per fact. If another note needs it, link to the home note.
2. Write only what the owner said. No inference, no advice, no research results.
3. One line per fact: `- [stated] fact ([capture](relative path))`.
4. Use absolute dates ("2026-12-06"), never "today" or "last week".
5. A new fact that replaces an old one rewrites the old line and keeps history: `now X (previously Y)`.
6. Note files are kebab-case slugs: `job-search.md`, `jane-doe.md`.

## Never store
Passwords, API keys, government ID numbers, card or bank account numbers. Say "not stored" and skip the line. The capture file skips them too.

## Private material
If the owner says "private", write the capture to `_private/captures/` and the notes to `_private/areas|people|topics/`. `_private/` is gitignored. Public notes never link into it.
