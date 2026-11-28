# Challenges

## Challenge 1: Not understanding the data format
- **What happened?** I didn't get what was inside `data.jsonl`. Every line had pairs like `["c", 1000]` and `["r", -1]`. I thought `c` meant charge, `r` meant refund, and the number was some person's ID.
- **What did I try first?** I guessed from the letters and numbers, and I got confused about what to add and what to skip.
- **How did I find the cause?** I read the issue text in `README.md`, then opened `test_contract.py`. The tests call `workflows.net(...)` with pairs like `('c', 1001), ('c', 1001), ('r', -1), ('r', -1)` and expect `1000`. That showed me that the first value is an event ID and the second is the amount in paise, with refunds as negative numbers.
- **What fixed it?** I add an amount only the first time an event ID appears, and skip repeats.
- **What would I do differently?** Read the test file first. The expected outputs explain the data much faster than guessing.

## Challenge 2: Running the tests on Windows
- **What happened?** `python3 -m unittest` didn't work on my laptop. With `python`, the output was over 2500 lines and I couldn't find my results.
- **What did I try?** I used `python` instead of `python3` and saved the output to a file.
- **How did I find the cause?** Most of the lines were long error messages from the 244 tests that are meant to fail at the start.
- **What fixed it?** I filtered the output with `python -m unittest -v 2>&1 | findstr "test_net"`. To see one error properly, I ran a single test: `python -m unittest test_contract.ContractTests.test_net_01`.
- **What would I do differently?** Filter the output from the start and check the baseline numbers in `STUDENT-START.md` first.

## Challenge 3: What counts as a duplicate in `net`
- **What happened?** I wasn't sure what to do if the same ID came again with a different amount, or if two different IDs had the same amount.
- **What did I try first?** I thought about it on paper, for example `("a", 100)` followed by `("a", -100)`.
- **How did I find the answer?** The README says a repeated ID always has the same payload, so the first one wins. The extended test `[("a", 114), ("b", 114)]` expects `228`, so the ID decides what a duplicate is, not the amount.
- **What fixed it?** `seen` stores event IDs, and only the first occurrence is added. I added a regression test for the same amount with different IDs.
- **What would I do differently?** Check these edge cases before writing the loop.

## Challenge 4: The rules for `state`
- **What happened?** My first list of rules for `state` missed one case: a refund bigger than the captured amount is also `invalid`.
- **How did I find the cause?** I compared my rules with the cases in `test_extended_contract.py`, for example `(114, 115)` expects `invalid`.
- **What fixed it?** I check `invalid` first (`refund < 0 or capture - refund < 0`). Then I check a zero refund, a full refund, and everything else is `partial`. If `invalid` came later, `-2` or `115` could end up as `partial` or `refunded`.
- **What would I do differently?** Write down all the boundary cases before writing the function.

## Challenge 5: Getting `match` right
- **What happened?** My first versions of `match` passed some cases but failed others. `" TX100 "` didn't match `"tx-100"`, and a reference with no matching row (`other128`) returned `short` when it should return `missing`.
- **What did I try?** First, my `strip("")` didn't remove the spaces, so I changed it to `strip()`. For `missing`, I tried three things: returning it when `rows` is empty, checking `total == 0`, and returning it inside the loop with `in`. Each one broke on another case. For example, a matching row with amount `0` isn't `missing`, and `tx-10` in `tx-100` is `True` with `in`.
- **How did I find the cause?** I traced the failing cases by hand and ran them.
- **What fixed it?** I clean the reference once, compare with `==`, add up the matching rows, and use a `found` flag. `missing` is decided after the loop, once I've looked at every row.
- **What would I do differently?** Trace the edge cases on paper before writing the code. I'd also move the cleaning into a small helper function if more places needed it.