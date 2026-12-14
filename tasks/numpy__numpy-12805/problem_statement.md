BUG: double decref of dtype in failure codepath. Test and fix
Discovered in #12748 and pinpointed there by @seberg and @pitrou, maybe related to #12750 (unlikely). The problem is only encountered when hitting the erroring codepaths after calling `PyArray_NewFromDescrAndBase` which steals a reference to `dtype`.

When I run the test without the fix I get test failures around the refcounts and this
```
*** Reference count error detected: 
an attempt was made to deallocate 12 (d) ***
```
printed as python exits

With the (newly refactored and extended) tests, everything passes and there is no error detected.
