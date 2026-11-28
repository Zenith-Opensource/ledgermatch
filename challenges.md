# Challenges

# Challenges Faced

## Challenge 1: Understanding Duplicate Events in net()

- **What happened?**  
  The original `net()` function counted duplicate payment events more than once.

- **What did you try first, and what did you observe?**  
  I first inspected the function and understood that it directly added every event amount without checking the event ID.

- **How did you find the cause?**  
  I checked how duplicate event IDs should be handled and identified that the function needed to remember previously processed IDs.

- **What change resolved it?**  
  I used a `set()` to store processed event IDs and counted an amount only when its ID had not appeared before.

- **What would you do differently next time?**  
  I would check duplicate-handling requirements and test repeated event IDs early.

## Challenge 2: Understanding Refund States in state()

- **What happened?**  
  The original function did not properly handle invalid, partial, and fully refunded amounts.

- **What did you try first, and what did you observe?**  
  I inspected the original conditional expression and observed that it only checked whether a refund existed.

- **How did you find the cause?**  
  I compared the function with the expected refund conditions and found that multiple cases were missing.

- **What change resolved it?**  
  I added separate conditions for invalid refunds, zero refunds, full refunds, and partial refunds.

- **What would you do differently next time?**  
  I would list all possible input cases before writing conditional logic.

## Challenge 3: Matching Settlement Records

- **What happened?**  
  The original `match()` function only checked an exact reference and amount pair.

- **What did you try first, and what did you observe?**  
  I inspected the function and found that it did not normalize references or combine multiple settlement amounts.

- **How did you find the cause?**  
  I compared the expected matching behaviour with the original implementation.

- **What change resolved it?**  
  I normalized references, collected all matching settlement amounts, calculated their total, and compared it with the expected amount.

- **What would you do differently next time?**  
  I would test different reference formats and multiple settlement entries before considering the function complete.

## Other Challenges

Understanding how the different files were connected was another important part of the task.

I explored `app.py`, `product.py`, `inputs.py`, and `workflows.py` to understand how input data moves through the application.

After completing the changes, I ran the complete test suite again.

The initial test result was 56 passing tests out of 300. After the fixes, all 300 tests passed successfully.

This helped me understand the importance of reading existing code, checking expected behaviour, and running regression tests after making changes.