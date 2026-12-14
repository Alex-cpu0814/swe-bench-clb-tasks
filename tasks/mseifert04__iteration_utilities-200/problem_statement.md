Functions and iterators ignore dynamic modifications to an iterator's `__next__` method during iteration

If an iterator subclassing a built-in iterator type (such as `filter`) dynamically modifies its `__next__` method (or `next` on Python 2) while being iterated over, several functions and iterators in `iteration_utilities` ignore the updated method and continue using the previous behavior.

Example:

```python
from iteration_utilities import all_isinstance, return_True

def make_modifying_iterator(item):
    def subiter():
        def newnext(self):
            raise ValueError('next call failed, because it was modified')
        Iterator.__next__ = newnext
        yield item

    class Iterator(filter):
        pass

    return Iterator(return_True, subiter())

# Should raise ValueError('next call failed, because it was modified')
all_isinstance(make_modifying_iterator(1), int)
```

Expected behavior:
When an input iterator's `__next__` method is replaced during iteration, subsequent iteration steps in `iteration_utilities` functions and iterators (including `all_isinstance`, `any_isinstance`, `groupedby`, `grouper`, `nth`, `partition`, `starfilter`, and other iterating utilities) should invoke the updated `__next__` method and propagate any exceptions it raises without memory leaks.
