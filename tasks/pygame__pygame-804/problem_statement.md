Fix bugs in event module
* `event.peek()` did not return a false value if no events were queued.
* `event.get(type)`  did not work with SDL2.
