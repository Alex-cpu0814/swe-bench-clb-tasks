`deepflatten` does not cleanly propagate exceptions raised during type checks for `types` and `ignore`

When `deepflatten` is given a custom class in `types` or `ignore` whose `__subclasshook__` raises an exception, iterating over `deepflatten` fails to propagate that exception cleanly.

Example:

```python
import abc
from iteration_utilities import deepflatten

class FailingIsinstanceClass(metaclass=abc.ABCMeta):
    @classmethod
    def __subclasshook__(cls, C):
        raise TypeError('isinstance failed')

list(deepflatten([1, 2, 3, 4], types=FailingIsinstanceClass))
list(deepflatten([1, 2, 3, 4], ignore=FailingIsinstanceClass))
```

Expected behavior:
Both calls should cleanly propagate the `TypeError('isinstance failed')` exception without leaking memory or continuing iteration in an invalid state.
