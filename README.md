> **Moved** to https://ylnhari.github.io/learn/ (repository `ylnhari/learn`). Pages here redirect.

# System Design, Visualized

Interview system design problems, each worked through as one interactive page: requirements, live back-of-envelope numbers, an architecture you can step through one request at a time, the deep dive, failure modes, trade-offs, and my own notes.

Live site: https://ylnhari.github.io/system-design/

- `index.html`: searchable map of all designs (reads `designs.json`)
- `designs/<slug>/index.html`: one page per problem; `designs/_template/` is the starting point
- `assets/ds.css`, `assets/kit.js`: shared design system and components
- `scripts/check.py`: run before every commit (`--browser` for rendering checks)
- `AGENTS.md`: the rules every agent follows (`CLAUDE.md` and `GEMINI.md` point to it)
