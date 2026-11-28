# Challenges

## Challenge 1
- What happened? I was initially confused about why duplicate payment events should only be counted once.
- What did I try first, and what did I observe? I looked at the existing  net() function and saw that it simply added every amount.
- How did I find the cause? I checked the assignment examples and the tests and understood that the same event ID can be received more than once.
- What change resolved it? I used a set to keep track of event IDs that had already been counted.
- What would you do differently next time? I would read the workflow rules and examples more carefully before changing the code.

## Challenge 2
When I added the regression test for the Reviewer Summary, the test initially failed because I passed the input data as strings instead of lists of rows. I checked inputs.py and understood that parse() expects rows. I changed the test data to the correct format, and the test passed.

## Challenge 3
The local website stopped opening after I stopped the Python server. I initially thought something was wrong with the website, but I learned that the server has to be running with python3 app.py while using the local URL.

## Other challenges
The main challenge was understanding how the different files were connected. After checking app.py, product.py, inputs.py, and workflows.py, the data flow became easier to understand.