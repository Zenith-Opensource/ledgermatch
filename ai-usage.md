# AI Tool Use

GitHub Copilot was used for implementation assistance, code suggestions, test creation,
and review. Typical prompts asked it to inspect a specific workflow or browser file,
explain the root cause of a failing test, propose a minimal implementation, add
focused regression cases, inspect a Git diff, and correct or refine generated code.
It assisted in identifying relevant code paths and applying focused edits.

AI-generated changes were not treated as authoritative. The student checked the
repository implementation, ran focused and complete unittest suites, inspected
command output and diffs, and accepted or changed suggestions only after they matched
the assignment and existing contracts.

ChatGPT was used for design guidance, code-review reasoning, debugging reasoning, and
stage-by-stage planning. Prompts covered why a set, explicit refund comparisons, or
one-pass settlement aggregation were appropriate; whether alternative approaches existed;
which files and tests a change would affect; and how to document the implementation
accurately. It was also used to summarize diffs and prepare stage reports.

The student reviewed the resulting changes, ran the commands described in this repository,
and made the final code and documentation decisions. Verification included the existing
contract tests, added Bug 1, Bug 2, and Bug 3 regressions, feature tests, complete
discovery runs, Git diff review, `git diff --check`, and browser POST/GET checks.
The student remains responsible for understanding and explaining every submitted
implementation detail and for verifying that the work matches the assignment.

No private secrets or credentials were submitted to AI tools. AI suggestions were tested
against the repository rather than accepted without verification.
