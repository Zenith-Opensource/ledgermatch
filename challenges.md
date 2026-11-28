# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1
At first, I was confused about which files I needed to change and what each function was doing.
I started by understanding the three functions in workflows.py.
I ran the test cases and around 244 were failed.
I re-read the problem statement and got my understanding clear.

After understanding their purpose, I worked on one function at a time.

## Challenge 2 

The first problem was that the same payment notification was being counted multiple times.
I understood that checking only the payment amount was not enough. I needed to check the event ID.
I solved this by using a set to remember the IDs that had already been counted.

## Challenge 3 

I initially needed to understand the difference between a partial refund and a complete refund.
I solved this by checking the refund amount against the original payment amount using simple conditions.

## Challenge 4

Another challenge was understanding that different settlement rows could belong to the same payment.
I solved this by cleaning the references and adding the amounts of all matching rows.

## What I learned

I learned that solving a coding problem is not just about writing code. Understanding the problem, checking different cases and testing the result are also important.
