 BUG: Ensure out argument is returned by identity for 0d arrays
This makes the following functions consistent with the behavior of ufuncs:

* `np.argmax`
* `np.argmin`
* `np.choose`
* `np.trace`
* `np.round`
* `np.take`

Previously they would unpack a 0d `out` array into a scalar return value. This broke code like:
```
x = np.empty(...)  # maybe 0d, who knows
x = np.take(..., out=x)
x = np.add(..., out=x)
```
because the call to `add` would end up with `x` as a scalar, giving a `TypeError`.
