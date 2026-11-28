<!-- # AI Tool Use

State either “No AI tools used” or list the tools and the parts of the work they assisted with.

For each use, describe what you asked for, what you accepted or changed, and how you verified the result. Do not paste private data or secrets into AI tools. You are responsible for understanding and defending all submitted code. -->
# AI Tool Use

## Tool used
Meta AI - code samajhne, bug fix karne aur `approach.md` / `ai-usage.md` likhne me help ke liye use kiya.

No private data or secrets pasted into AI tools. Sirf project ka code aur error screenshots share kiye.

## 1. Bug samajhna
**Kya pucha:** `workflows.py` aur `product.py` me settlement verdict galat kyu aa raha hai, duplicate aur follow-up wale bug kaha hai.

**Kya accept kiya / badla:** AI ne bataya ki `match()` ko saari settlement lines milni chahiye, sirf ek nahi. Maine khud code padh ke confirm kiya, phir apne haath se `product.py` me fix kiya. Blind copy-paste nahi kiya.

**Verification:** `python -m pytest -q` chalaya.

## 2. Website ka error fix karna
**Kya pucha:** Website pe `ValueError: too many values to unpack (expected 4, got 5)` aur phir `AttributeError: 'str' object has no attribute 'get'` kyu aa raha hai.

**Kya accept kiya / badla:** AI ne bataya ki `app.py` ko `FIELDS` me 4-tuple chahiye aur `evaluate()` ko `dict` input aur `(title, headers, rows)` output chahiye. Maine `app.py` khud khol ke check kiya, phir `FIELDS` aur `evaluate()` ko us format me badla.

**Verification:** `python app.py` chala ke browser me 4 tables check ki - Balances, Follow-up, Refund Review, Reconciliation Summary.

## 3. Extra feature - Reconciliation Summary
**Kya pucha:** Total expected / settled / difference aur missing / short / excess / matched count wali 4th table kaise banau.

**Kya accept kiya / badla:** AI ka logic liya, par counting apne `balances` table se ki taaki ek hi source of truth rahe.

**Verification:** Demo data se check kiya - Total expected 300.0, Total settled 250.0, Difference -50.0, Missing 0, Short 1, Excess 0, Matched 1. Aur `60 passed` aaye.

## Responsibility
Saara submitted code maine khud padha, samjha aur test kiya hai. Koi bhi cheez bina samjhe submit nahi ki. Agar reviewer puchega toh har bug aur har line defend kar sakta hu.