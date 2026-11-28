# Challenges I faced

## Choosing what counts as a duplicate

At first, I thought equal amounts could identify duplicate events. Working through the examples showed why that was wrong: two different event IDs can both carry 500 paise. I used event IDs in `net()` and kept all separate settlement rows in `match()`. This distinction prevents both inflated payment totals and lost settlement amounts.

## Understanding refund boundaries

The original refund check only tested whether the amount was nonzero. I had to compare the cumulative refund with the original capture instead. Checking negative and excessive refunds first made it easier to separate `captured`, `partial`, `refunded` and `invalid` without overlapping conditions.

## Handling split, zero and missing settlements

One failing example expected 1833 paise from two rows: ` PAY49 ` for 1783 and `Pay-49` for 50. An exact-row search could not match it. Normalizing the references and adding both rows fixed that case.

Another important detail was that a total of zero does not prove a settlement is missing. I added a separate `found` flag. In the browser, B with a zero-value row correctly showed `short`, while deleting its row showed `missing`.

## Fixing the browser's `NameError`

After moving `normalized()` into `workflows.py`, the browser failed with `NameError: name 'normalized' is not defined`. The traceback pointed to its use in `product.py`.

I resolved it by adding `normalized` to the import from `workflows`, saving the files and restarting `python3 app.py`. The browser then worked, and the six manual cases passed. This showed me why passing workflow unit tests does not cover the complete browser flow.

## Resolving the GitHub 403 error

My push was denied because Git was authenticated as `Devil-Atharva`, while my fork belonged to `anantahir219-ops`. I corrected the account setup, logged out of the mismatched account and configured Git with `gh auth setup-git`. The subsequent push succeeded.

## Keeping the progress report accurate

I kept the actual test progression: 56 passed / 244 failed, then 141 / 159, 216 / 84 and finally 300 / 0. The final recorded run was `Ran 300 tests in 0.004s`, followed by `OK`.

Smart Exception Triage and the added regression tests remain pending, including automated browser and feature tests. The six browser checks were manual checks, separate from the 300 supplied tests.
