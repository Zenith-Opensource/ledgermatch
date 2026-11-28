# AI Tool Use

ChatGPT and Codex assisted with this evaluation. AI assistance was substantial and includes explanations, code and test drafting, repository inspection, execution of checks and documentation updates; this contribution should not be represented as unaided work.

## ChatGPT: earlier guidance

ChatGPT explained the three workflow contracts, suggested fixes for event deduplication, refund classification and settlement matching, and proposed regression tests and documentation. It also suggested Smart Exception Triage and an Investigation Dashboard. Those feature proposals are deferred and are not implemented in this continuation.

Earlier proposed application tests were treated as suggestions rather than evidence: they were checked against the real APIs and validation rules. Guessed input handling, feature-priority assertions and unverified test-count claims were not copied as facts.

## Codex: non-feature continuation

Codex inspected the actual local repository, branch, working tree, source files, supplied tests and assignment guidance, including the Student Guide PDF. It preserved the eight workflow tests already present locally, changed `product.py` to share reference normalization and display `excess payout`, drafted ten application/HTML/HTTP regression tests, and completed these four root documents.

The accepted implementation keeps `workflows.match()` returning `excess`, preserves existing payment order and signed integer-paise differences, and adds no original feature. The tests use the real `evaluate()` and `render()` input shapes and existing server behavior.

## Verification and responsibility

Codex reproduced the starter suite from `0fc2a4f`: 300 tests, 56 passed, 244 failed, no errors. It verified the supplied 300 tests, the full 318-test suite and `demo.py` processing 6,000 records, and compared protected tests/data with the starter. Automated application tests check rendered cells and local HTTP behavior, rather than assuming that passing workflow tests proves the browser integration.

Codex also exercised ten scenarios in the running browser on 28 November 2026: default short payout, all matched, excess payout, present-zero and missing settlements, normalized references, five refund boundaries, duplicate line IDs, invalid integer input and a blank settlement section. Resulting tables and validation alerts matched expectations; the inputs and observed results are recorded in `approach.md`. These browser checks are separate from the automated test count.

AI-generated changes and documentation still require the student's review and understanding. The student must be able to explain the submitted code and predict changed results during the viva. One original feature, its tests and its normal/edge browser demonstration remain pending, so the evaluation is not complete.
