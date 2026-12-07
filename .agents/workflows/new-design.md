---
description: Create a new system design page from an interview question and Hari's notes
---

1. Ask Hari for anything missing from: the question as worded, company and round, what he answered, what went well or badly, what the interviewer pushed on.
2. Follow "Adding a design: the steps" in AGENTS.md exactly (slug, copy `designs/_template/`, research, fill all 12 sections, add the `designs.json` entry).
3. Run `python scripts/check.py --browser`; fix every FAIL.
4. Open the page in the browser in light and dark mode; step through every flow and drag every slider to both ends; fix anything clipped, overlapping, cramped or empty.
5. Report: the slug, the page path, the check output's last line, and any facts you could not verify. Do not push unless Hari asks.
