# Approach

## Problem understood
In your own words, describe the user problem and the behavior that needs to change.

## Codebase map
List the files or modules you inspected and explain how data moves through the application.

## Plan
Describe the implementation steps and why you chose them. Include important alternatives you considered.

## Implementation summary
Link each change to its GitHub issue, commit, or PR file. Explain how the pieces fit together.

## Verification
List commands run, tests added or changed, and observed results. Include screenshots or sample output where useful.


# Approach

## How I worked
For each function I read the rule in the guide, read the starter code, solved a
small input by hand, compared my hand answer with what the code returned, and
then thought about which input could break my fix. I fixed one function at a
time and ran the tests after each one.

## Fix 1: net()
**Starter code:** `return sum(amount for key, amount in events)`.
It adds every amount and never uses the event ID.

**Problem:** the same notification can arrive twice, and the rule says a
repeated event ID is counted once. The starter counts the repeat too.

**Expected vs actual:** net([("c", 1000), ("c", 1000), ("r", -100)]) should be
900. The starter gives 1900. The supplied test test_net_01 showed `2000 != 1000`.

**Fix:** I keep a `seen` set of event IDs. If an ID is already in `seen` I skip
it, otherwise I add it and add its amount. Refunds are already negative, so
plain addition works.

**Alternative I rejected:** removing duplicates by amount. That would break
net([("a", 500), ("b", 500)]), which must be 1000, because two different
events can have the same amount.

**Evidence:** <paste your test command and result>

## Fix 2: state()
**Starter code:** `return "refunded" if refund else "captured"`.
It only checks whether the refund is zero.

**Problem:** the rule has four outcomes (captured, partial, refunded, invalid)
and the starter can only return two. A partial refund shows as refunded, and an
over-refund is not marked invalid.

**Expected vs actual:** state(1000, 200) should be partial and state(1000, 1001)
should be invalid. The starter returns refunded for both.

**Fix:** check invalid first (refund < 0 or refund > capture), then zero is
captured, equal to the capture is refunded, and anything else is partial.
Invalid goes first so an out-of-range value cannot reach the other branches.

**Boundaries I checked:** -1, 0, 1, 999, 1000, 1001.

**Evidence:** <paste your test command and result>

## Fix 3: match()
**Starter code:** it returns matched only if one row is exactly (ref, expected),
otherwise missing.

**Problem:** (1) "tx-3" and "TX3" are treated as different references,
(2) rows are never added, so 500 + 500 cannot match 1000, and (3) there is no
short or excess result.

**Expected vs actual:** payment A (expected 1000, rows 500 and 500) should be
matched. Payment B (expected 1000, row 900) should be short by 100.

**Fix:** I normalise references (strip spaces, lowercase, remove hyphens), collect
the amounts of all rows with the same normalised reference, return missing only
if no row was found, and otherwise compare the sum with the expected amount.

**Zero-row edge case:** I check whether the list of found rows is empty, not
whether the total is zero. A row with amount 0 gives [0], which is not empty, so
match("tx-3", 0, [("TX3", 0)]) is matched and not missing.

**Evidence:** <paste your test command and result>

## Feature: 
