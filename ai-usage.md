# AI Tool Use

Tools used: Claude (Anthropic).

- **Understanding the repo & data:** I took help of claude as i was confused
  with the 'c' and 'r' whether they were the charge or refund or a event id, it
  also helped me with the code base understanding
- It suggested me edge cases for state function and pointed out the missing
  `refund > capture` case and that `invalid` must be checked first. And in match
  function I iterated on the logic with hints from Claude (normalizing the
  reference once, using `==` instead of `in`, and using a `found` flag so
  `missing` is decided after the loop). I wrote the final code myself.
- **Regression tests:** Claude explained what regression tests are, gave one
  example, and suggested a table of edge cases for `net`, `state`, and `match`.
  I wrote the 17 tests in `test_regression.py` with help of claude and ran them.
- **Docs:** Claude helped draft `approach.md`, `challenges.md`, and
  `optimizations.md` based on what I told it. I edited and verified all facts
  myself.

**Verification:** I ran `python -m unittest -v` myself. Starter baseline was
56 passed / 244 failed (300 total). After my fixes and regression tests, all
317/317 tests pass (300 supplied + 17 regression).