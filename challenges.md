# Challenges

## Obstacles Encountered & Resolutions
- **Stale UI output after editing inputs:** While testing follow-up notes in the browser app (`http://127.0.0.1:8765`), removing text from the input box did not immediately update the tables until the form was re-submitted. Re-running the form confirmed that the Python backend recalculates results on each submission.
- **Preserving commas inside follow-up notes:** Notes such as `Asked bank on Monday, waiting for reply` contain commas, which can accidentally split note text if parsed naively. Using `partition(',')` splits only on the first comma separating the reference from the note text.
- **Validating references and edge cases:** Needed to handle empty notes, notes exceeding `MAX_NOTE`, unknown payment references, and multiple notes for the same normalized reference without breaking existing test cases.
- **Git pager / terminal inspection:** Viewing `git diff` in the terminal paused at the pager prompt (`:`), so pressing `q` or advancing through the diff was needed to inspect all added/modified lines in `product.py`.
-