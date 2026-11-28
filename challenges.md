# Challenges

## Challenge 1: Settlement matching boundary case

- **What happened?** The `match()` function initially treated a total settlement amount of zero as a missing payment.
- **What did you try first, and what did you observe?** The main matching tests passed, but an additional boundary check showed that an existing zero-value settlement should be classified as matched when the expected amount is also zero.
- **How did you find the cause?** I checked whether the payment reference existed separately from checking its total amount.
- **What change resolved it?** I introduced a `found` boolean variable to track whether a matching settlement row exists.
- **What would you do differently next time?** I would check boundary cases alongside the normal test cases earlier.

## Challenge 2: Python syntax error

- **What happened?** While updating `match()`, I missed the colon at the end of an `if` condition.
- **What did you try first, and what did you observe?** I reviewed the code and identified the missing colon.
- **How did you find the cause?** I checked the `if` statement syntax.
- **What change resolved it?** I added the missing colon and ran the boundary checks again.
- **What would you do differently next time?** I would check Python syntax carefully before running the tests.

## Challenge 3: Opening the web application

- **What happened?** The browser initially returned a 404 error when opening the application.
- **What did you try first, and what did you observe?** The browser requested a URL containing an extra query parameter, while the application handled the root path.
- **How did you find the cause?** I checked the URL shown in the server request log.
- **What change resolved it?** I entered `http://127.0.0.1:8765/` directly in the browser.
- **What would you do differently next time?** I would verify the exact URL before troubleshooting the application code.

## Other challenges

The main workflow and application checks were straightforward after these issues were resolved. I ran the complete test suite, checked the demo output, and verified the required campus shop scenario in the browser.