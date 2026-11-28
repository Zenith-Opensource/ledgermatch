# Challenges

## Understanding the intentionally broken workflows
The first challenge was tracing 244 failing tests to only three workflow functions. The failures showed repeated totals, truthiness-based refund states, and raw reference matching.

**Resolution:** I read the existing functions and supplied contract cases, then fixed only `net`, `state`, and `match` in `workflows.py`.

## Preserving the existing application architecture
The dashboard needed many new sections, but the project did not use a framework or frontend build system.

**Resolution:** I kept `app.py` as the standard-library server and added rendering to existing `render` and `evaluate` functions. The follow-up notes use a local JSON file rather than a database.

## Verifying the backend scenario manually
A first direct Python check passed string lists instead of the CSV row lists expected by `evaluate`, so it failed with the existing column-count validation.

**Resolution:** I reran the scenario with each row represented by a three-column list, matching the browser CSV parsing. It confirmed A as matched, B as short, then matched and excess in the two B changes.

## Keeping exception and excess amounts understandable
The reconciliation difference is signed (`expected - settled`). A short payment was initially displayed with a negative sign in the exception table.

**Resolution:** I changed only the display row to use the absolute difference, while keeping `difference` signed in the full reconciliation table.

## Other checks
No major environment or dependency blockers occurred. Python 3 was available, the app uses the standard library, and all original tests were preserved and passed after the minimal workflow changes.
