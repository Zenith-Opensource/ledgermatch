# Challenges

## Challenge 1 - Git and terminal errors

Initially, I was unable to create a branch because I was running Git commands outside the repository folder.

I tried running git status, but it showed "not a git repository".

Later, I found that I was in the parent folder. I used cd ledgermatch to enter the correct folder, and the commands started working.

Next time, I will check the terminal location before running Git commands.

## Challenge 2 - Running test cases

While testing the first bug, I got an error even though the code was correct.

The problem was that I had opened a new terminal in the parent folder. After changing the directory, the test ran successfully.

## Challenge 3 - Website showing old results

After fixing the three bugs, the website was still showing incorrect payment and refund results.

The Python server was running with the old code. I stopped the server using Ctrl+C and started it again using python app.py.

After refreshing the website, the results were correct.

Next time, I will restart the server after making changes to the Python backend.

## Other challenges

Understanding the difference between duplicate payment events and multiple settlement entries was slightly confusing.

I understood that repeated event IDs should be counted only once, but different settlement entries with the same amount should still be added.

It took time to add priority feature. It was kind of difficult to sort it out.
