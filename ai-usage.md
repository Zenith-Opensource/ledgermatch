# AI Tool Use

AI tool: GitHub Copilot coding assistant (MAI Code 2 Flash).

I used it to inspect the repository, identify the three workflow defects, edit the existing Python and frontend files, run the supplied unittest suites, and prepare the required documentation and viva guide.

Accepted changes were limited to the existing workflow functions, existing evaluation/server/UI structure, one JSON-backed follow-up notes feature, styles, and documentation. I reviewed the changed files and reran the supplied tests rather than modifying or weakening tests.

Final verification used:

- `python3 -m unittest discover -v`: 300/300 passed.
- `python3 -m unittest -v test_contract`: 60/60 passed.
- `python3 -m unittest -v test_extended_contract`: 90/90 passed.
- `python3 -m unittest -v test_scale_contract`: 150/150 passed.

I also ran the required A/B scenario through `product.evaluate` and verified B as short at 900 paise, matched at 1000 paise, and excess at 1100 paise.
