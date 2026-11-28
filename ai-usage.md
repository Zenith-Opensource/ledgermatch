# AI Tool Use

State either “No AI tools used” or list the tools and the parts of the work they assisted with.

For each use, describe what you asked for, what you accepted or changed, and how you verified the result. Do not paste private data or secrets into AI tools. You are responsible for understanding and defending all submitted code.


---

## Addendum: AI Tool Use Disclosure (Exception Center & Insights Upgrade)

- **AI Assistant Used:** Antigravity coding assistant.
- **What AI generated:**
  - Restored `workflows.py` from the provided reference specification.
  - Designed and wrote `money.py`, `exceptions_core.py`, `investigation_store.py`, `analytics_core.py`, `app.py` routing/API extensions, `index.html` navigation integration, `exceptions.html`, `insights.html`, `style.css`, `app.js`, `WALKTHROUGH.md`, and new `unittest` suites (`test_money_format.py`, `test_exceptions_center.py`, `test_investigation_store.py`, `test_analytics.py`, `test_api.py`).
- **What was reviewed and verified:**
  - Protected files (`data.jsonl`, `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`) were checked via `git status` and never modified.
  - Verified full `unittest` suite, `demo.py` diff against baseline, WCAG AA contrast ratios via Python script, hand-computed KPIs against `data.jsonl`, live HTTP endpoints via `curl`, server restart persistence, and live browser flows + responsive layouts (catching and fixing `Escape` close, `375px` overflow, and SVG pointer-events).
