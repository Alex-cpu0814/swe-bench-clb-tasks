Length-hint errors and overflow values are not handled properly across `iteration_utilities` iterators

When wrapping an iterable whose `__length_hint__` raises an exception or returns a value that exceeds `sys.maxsize` (or causes the computed length hint to overflow `sys.maxsize`), calling `operator.length_hint()` or `list()` on `iteration_utilities` iterators does not propagate the error properly.

Example:

```python
import operator
import sys
from iteration_utilities import accumulate

class FailLengthHint:
    def __init__(self, it):
        self.it = iter(it)
    def __iter__(self):
        return self
    def __next__(self):
        return next(self.it)
    def __length_hint__(self):
        raise ValueError('length_hint failed')

class OverflowLengthHint:
    def __init__(self, it, length_hint):
        self.it = iter(it)
        self.lh = length_hint
    def __iter__(self):
        return self
    def __next__(self):
        return next(self.it)
    def __length_hint__(self):
        return self.lh

acc1 = accumulate(FailLengthHint([1, 2, 3]))
operator.length_hint(acc1)  # should raise ValueError('length_hint failed')
list(acc1)                  # should raise ValueError('length_hint failed')

acc2 = accumulate(OverflowLengthHint([1, 2, 3], sys.maxsize + 1))
operator.length_hint(acc2)  # should raise OverflowError
list(acc2)                  # should raise OverflowError
```

Expected behavior:
All iterators supporting length hints (`accumulate`, `clamp`, `grouper`, `intersperse`, `merge`, `replicate`, `roundrobin`, `sideeffects`, `successive`) should cleanly propagate exceptions raised by underlying `__length_hint__` calls and raise `OverflowError` when the underlying or resulting length hint overflows, without leaking memory.
