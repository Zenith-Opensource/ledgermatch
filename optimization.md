# Optimizations

## Duplicate Detection

I used a set to store event IDs. This helps in checking whether an event has already been counted without searching through a list every time.

## Reference Normalization

I normalized the main payment reference before starting the loop so that the same operation does not happen again and again.

## Settlement Calculation

I used a single loop to calculate the total settlement amount. I also used a boolean variable to check whether a matching settlement exists.

## Readability

I used simple loops, conditions and variable names so that the code is easy to read and understand.

## Trade-offs

Using a set requires some extra memory, but it makes checking duplicate IDs easier.

## Before and After

Before the changes, duplicate payments were counted twice and settlement results were incorrect. After the changes, the website displayed the correct payment amounts and statuses.

I did not perform any separate speed tests.

## Future Improvements

In the future, settlement records can be stored in a dictionary to avoid checking all the records for every payment.