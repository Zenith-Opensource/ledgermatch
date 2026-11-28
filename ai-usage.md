# AI Tool Use
# AI Tool Use

## AI Tools Used

I used ChatGPT as an AI assistant during this evaluation.

### 1. Understanding the Codebase
- **What I asked:** I asked for help understanding the purpose of different Python files and how data flows through the application.
- **What I accepted or changed:** I used the explanations to understand the roles of `app.py`, `product.py`, `inputs.py`, and `workflows.py`.
- **How I verified it:** I inspected the actual source code and followed how functions call each other.

### 2. Debugging the Workflow Functions
- **What I asked:** I asked for help understanding the bugs in `net()`, `state()`, and `match()` and how to correct their logic.
- **What I accepted or changed:** I reviewed the suggested logic and used the solutions involving a set for duplicate event IDs, conditional checks for refund states, and normalized references with combined settlement amounts.
- **How I verified it:** I ran the project's complete test suite using `python -m unittest discover -v`. All 300 tests passed after the changes.

### 3. Documentation Assistance
- **What I asked:** I asked for help organizing and writing the approach, challenges, and optimization documentation.
- **What I accepted or changed:** I used the explanations to prepare the documentation and kept the descriptions related to the actual code changes.
- **How I verified it:** I checked the documentation against the source code and the test results.

## Responsibility and Understanding

I am responsible for the submitted code and documentation. I reviewed the suggested changes, checked the implementation, and ran the test suite to verify the results.

I understand that AI suggestions should not be accepted without checking whether they match the project requirements.