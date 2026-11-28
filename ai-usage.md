# AI Tool Use

State either “No AI tools used” or list the tools and the parts of the work they assisted with.

For each use, describe what you asked for, what you accepted or changed, and how you verified the result. Do not paste private data or secrets into AI tools. You are responsible for understanding and defending all submitted code.

# AI Usage Disclosure

## Tool Used

**ChatGPT (OpenAI)**

## 1. Understanding the problem and codebase

- **What I asked:** I used ChatGPT to help understand the LedgerMatch problem statement, the expected behavior of the functions, and the flow between application files.
- **What I accepted or changed:** I used the explanations to understand the requirements and guide my debugging process. I inspected the actual code and worked through the changes in my project.
- **How I verified it:** I compared the implementation with the assignment requirements and ran the provided tests.

## 2. Debugging assistance

- **What I asked:** I shared failing test outputs and code snippets to understand why the reconciliation functions were producing incorrect results.
- **What I accepted or changed:** ChatGPT helped identify issues involving duplicate event IDs, refund conditions, and settlement reference matching. I applied and reviewed the suggested changes in `workflows.py`.
- **How I verified it:** I ran the automated test suite and checked that the regression tests passed.

## 3. Feature implementation

- **What I asked:** I asked for help designing a Payment Exception Work Queue that could prioritize payment issues for finance reviewers.
- **What I accepted or changed:** I used assistance with the feature logic, priority classification, output structure, and test design. I reviewed the implementation and used the priority rules in `product.py`.
- **How I verified it:** I added `test_feature_work_queue.py`, checked the missing-settlement priority case, and ran the test suite.

## 4. Documentation and explanations

- **What I asked:** I used ChatGPT to help organize the implementation approach, document challenges, and explain optimization choices.
- **What I accepted or changed:** I reviewed and adapted the documentation to reflect the work performed in the project.
- **How I verified it:** I checked the documentation against the actual code changes, tests, and local application behavior.

## Responsibility

AI assistance was used as a learning and development aid. I am responsible for the submitted code and documentation. I will continue reviewing the implementation and preparing to explain the logic, design decisions, test cases, and feature behavior during the project evaluation.