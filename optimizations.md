# Optimizations

## Implemented
I improved the reliability of the payment matching logic by handling duplicate events and multiple settlement rows correctly.
I also added a Reviewer Summary to make the results easier to understand without having to manually check all the rows.
I did not take any performance measurements, so I have not included any made-up numbers.

## Considered but not implemented
I considered making bigger changes to the structure of the project, but I kept the changes small so that I would not break the existing application or supplied tests.

## Future improvements
With more time, I would improve the website layout and make the Reviewer Summary more visual. I would also add more tests for unusual payment and settlement cases.