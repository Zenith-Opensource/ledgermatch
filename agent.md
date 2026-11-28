# Work Log

## 1. Prevent duplicate postings

AI assistance inspected the repository and reviewed the existing local
`net()` draft. It kept the set-based fix, added regression tests, ran the
starter and evaluation checks, captured the evidence, and drafted the notes.
The starter ran in a detached worktree at `main`. The original suite and
the dataset stayed intact. Evidence uses synthetic rows. Test screenshots
show actual command output in a browser with the local directory prefix
removed from failing tracebacks.

## 2. Classify refunds and reversals

AI assistance added explicit refund checks, kept the original `capture`
parameter, added two regression tests, and recorded the browser and test
results. The targeted run was green. The full run still showed the
settlement matching failures.

## 3. Reconcile settlement records

AI assistance shared the reference normalization rule, added settlement
totaling and a clear excess label, and added workflow and browser
regression tests. It verified the same browser inputs before and after,
ran the full suite and demo, and prepared the pull request. The original
feature was deferred at the student's request.

We improved the UI with the help of AI.
