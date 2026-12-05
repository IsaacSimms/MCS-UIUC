# MP2 Starter Code Errata (Fall 2024)

There are some elements of dead code in the provided starter files across MP1 and MP2. Ignore the following items to avoid confusion:

- **`Application::JOINADDR`**: Do not read or write this member. It appears in the starter code, but it is not used in a meaningful way.
- **`MP1Node::nodeStart` (`servaddrstr`)**: The first argument, `servaddrstr`, is not used internally, though it remains part of the function signature for compatibility with the existing grader. The starter code already calls this function for you, so you can ignore it.
- **`Application::getjoinaddr(void)`**: `Application.cpp` initializes an unused local variable in the `Application::Application(char *infile)` constructor:

  ```cpp
  Address joinaddr;
  joinaddr = getjoinaddr();
  ```

  Because `joinaddr` is never used and this is the only call to `getjoinaddr`, you can ignore `Application::getjoinaddr(void)` as well.
