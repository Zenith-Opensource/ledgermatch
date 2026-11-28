# Approach

## Problem understood

The goal was to check payment and settlement records accurately. The system needed to handle duplicate payment events, refunds, and settlement mismatches while generating clear reports.

## Codebase map
<!-- List the files or modules you inspected and explain how data moves through the application. -->

workflows.py: Main fixes were made here.
products.py: A few small changes were made.
app.py: Handles the web application, validates user input, displays reports, and provides the CSV download feature.
index.html: Contains the web interface and input form.
style.css: Handles the application's appearance.
Test files: test_contract.py, test_extended_contract.py, test_scale_contract.py, and my additional regression_test.py.
Other Python files: Inspected to understand the application flow.
The data flows from the web form to app.py, where inputs are validated and passed to product.py. The workflow functions process the records, and the results are displayed as reports. Users can also download these reports as a CSV file that can be opened in Excel.

## Plan
<!-- Describe the implementation steps and why you chose them. Include important alternatives you considered. -->

I divided the problem into smaller functions so that each part could be implemented and checked independently.
Handle duplicate payment events using event IDs.
Calculate payment totals while considering signed amounts, including refunds.
Check refund amounts and classify payment statuses.
Normalize references and match settlement records, including multiple rows for the same reference.
Combine the results into payment reports.
Add a CSV download feature so users can save the generated reports.
I chose to keep the workflow logic separate from the web application to make the code easier to understand, test, and maintain.

## Implementation summary
<!-- Link each change to its GitHub issue, commit, or PR file. Explain how the pieces fit together. -->

Modified net() to count only the first occurrence of each event ID, preventing duplicate notifications from being counted twice.
Modified state() to validate capture and refund amounts and classify payments as captured, partial, refunded, or invalid.
Modified match() to normalize references by ignoring case, hyphens, and surrounding spaces. It also adds multiple settlement rows for the same reference and identifies missing, matched, short, and excess payments.
Added normalized() in workflows.py to keep reference normalization in one place.
Updated app.py with create_csv() to convert report tables into CSV format.
Added get_tables() to reuse the input validation and report-generation logic.
Added respond_download() and updated do_POST() to handle CSV download requests separately from normal report requests.

## Verification
<!-- List commands run, tests added or changed, and observed results. Include screenshots or sample output where useful. -->
Ran the complete automated test suite using python -m unittest discover -v.
Observed result: 300 tests passed, 0 failures.
Added regression tests in regression_test.py for duplicate events, refund statuses, settlement matching, reference normalization, and CSV generation.
Manually tested the application using sample inputs.
Tested the CSV download through the browser and confirmed that the downloaded file opened successfully in Excel.