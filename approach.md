<!-- # Approach

## Problem understood
In your own words, describe the user problem and the behavior that needs to change.

## Codebase map
List the files or modules you inspected and explain how data moves through the application.

## Plan
Describe the implementation steps and why you chose them. Include important alternatives you considered.

## Implementation summary
Link each change to its GitHub issue, commit, or PR file. Explain how the pieces fit together.

## Verification
List commands run, tests added or changed, and observed results. Include screenshots or sample output where useful. -->

# Approach

## Problem understood
LedgerMatch me payment reconciliation galat ho rahi thi. Ek hi order ke liye expected amount aur actually settled amount ka sahi verdict nahi aa raha tha. Duplicate settlement lines, follow-up list aur refund review me galat rows dikh rahe the. User ko ye bhi nahi pata chal raha tha ki total me kitna expected tha, kitna settled hua aur kitne order missing / short / excess / matched hai.

Badlaav jo chahiye tha:
- Settlement ka verdict sahi ho: missing, short, excess, matched
- Follow-up me sirf un-matched order aaye
- Refund review me duplicate event 1 hi baar dikhe
- Ek naya Reconciliation Summary table add ho

## Codebase map
Maine ye files check ki:
- `app.py` - Web server hai. `FIELDS` se input leta hai, CSV me badalta hai, `evaluate(datasets)` ko bhejta hai aur `(title, headers, rows)` wale tables ko HTML me dikhata hai.
- `product.py` - Main logic hai. `FIELDS`, `evaluate()` aur Summary yahi hai.
- `workflows.py` - Helper functions hai: `net(capture, refund)`, `state(capture, refund)` aur `match(ref, expected, settlements)`.
- `demo.py` - Demo data chalata hai.
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py` - 60 tests hai jo contract check karte hai.

Data flow:
`Browser form -> app.py (CSV -> datasets dict) -> product.py evaluate() -> workflows.py (match/state/net) -> 4 tables -> Browser`

## Plan
1. Pehle `workflows.py` aur `product.py` padh ke samjha ki data kaha se kaha ja raha hai.
2. 3 bug fix kiye:
      - `match()` ko saare settlement lines deke verdict nikala, sirf ek line se nahi.
      - Follow-up me sirf `st != "matched"` wale rows rakhe.
      - Refund review me `(ref, capture, refund)` ka `seen` set lagake duplicate hataye.
3. Naya feature banaya: Reconciliation Summary. `balances[1:]` se total expected, total settled, difference aur missing/short/excess/matched ki counting ki.
4. `app.py` ke saath mismatch fix kiya: `FIELDS` ko 4-tuple `(key, label, hint, example)` me badla aur `evaluate()` ko aisa banaya jo `dict` (app.py se) aur `list-of-dict` (tests se) dono handle kare, aur `(title, headers, rows)` return kare.
5. Alternative socha tha: Summary ko alag function me banana. Par `evaluate()` ke andar hi banaya taaki ek hi jagah se saari tables aaye aur test na toote.

## Implementation summary
- `product.py`:
    - `FIELDS` ko `app.py` ke format me badla.
    - `evaluate()` me input normalize kiya, duplicate settlement / follow-up / refund logic fix kiya.
    - Naya 4th table `Reconciliation Summary` add kiya.
- `workflows.py`: `net`, `state`, `match` ka use kiya, logic wahi rakha taaki purane test na toote.

## Verification
Commands jo chalaye:
```bash
python -m pytest -q
# 60 passed in 0.25s

python app.py
# http://127.0.0.1:8765 pe khola
