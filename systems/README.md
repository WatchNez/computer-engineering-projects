[← All projects](../README.md)

# Systems programming in C and board logic in Java

I worked on these projects in my programming classes at George Mason. I’ve kept the course code private.

## A small Linux shell

I built a shell that reads a command, starts a program and waits for it to finish. I wanted to be able to tell what happened when a command failed.

If I typed a program name that didn’t exist, the shell needed to tell me that and still be ready for the next command. I learned how the shell and the program it starts can take different paths after a call to `fork`. I also used `waitpid` to tell whether a program returned an exit code or a signal terminated it.

## A priority queue

I used a max heap to keep the highest priority item at the front of a queue. I learned that the whole array doesn’t have to be sorted for me to know which item comes out next.

I also built a stack that used a growing array. Comparing the two helped me separate how I stored the values from how I chose which one to take out. On the stack, the last item I added came out first. In the queue, a higher priority item could come out first even if it had been there longer.

## A linked list

I had to handle a list with just one item. Both ends point to the same node. Removing it means the list is empty, and neither end should still point to memory I just freed. That made it easier for me to see why a change to one pointer can affect the rest of a program.

## Connect-N in Java

I worked on the board logic for a game where players drop pieces into columns. I added checks for legal moves and wins. I also worked on the part of the computer player’s search that considers how the other player might respond.

The tricky part was keeping a possible move separate from a real one. I used a copy of the board so the computer could try a move without changing the game on screen.

The course starter code included the interface, the scoring rules and part of the search.
