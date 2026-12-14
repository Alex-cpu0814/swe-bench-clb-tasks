BUG: searchsorted: passing the keys as a keyword argument
```python
import numpy as np
a = np.arange(5)
```

The docstring of `ndarray.searchsorted` claims it has a signature of
```python
a.searchsorted(v, side='left', sorter=None)
```
However, trying to pass `v` as a keyword argument (`a.searchsorted(v=3)`) fails with a `TypeError`. The docstring also claims that `np.searchsorted` works the same as `ndarray.searchsorted` but `np.searchsorted(a, v=3)` works as expected.

This changes the name of the parameter from `keys` to `v`.
