BUG: Add missing check for 0-sized array in ravel_multi_index
In wrap and clip modes ravel_multi_index crashes or gave
invalid results if input arrays were empty but the shape not.


---

A small silly fix from 7 years ago I found while trying to clean up my branches a bit.
