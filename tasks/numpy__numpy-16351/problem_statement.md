BUG: Fix small leaks in error path and ``empty_like`` with shape
The error path leak I noticed randomly, since we did not have a test for it, otherwise
a leak checker would have noticed it.
The other leak is tricky, because tracemalloc should have notified us about it, but
unfortunately it is public API that you are supposed to `free` that object, so that is
not possible. Thus it was only found with a full valgrind leak-check run, and without
manually narrowing things down and controlling it, that takes 24 hours so I never
bothered it (since I assumed pytest-leaks finds all things).

In any case, these are trivial fixes, the only question would be if someone thinks the test is dangerous...
