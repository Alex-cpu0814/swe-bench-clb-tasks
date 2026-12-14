`deepflatten` crashes or corrupts state on `copy.copy()` and invalid `__setstate__()` inputs

There are two issues with copying and restoring state on `deepflatten` iterators:

1. **Shallow copying via `copy.copy()` is unsafe**:
   Advancing a `deepflatten` iterator, creating a shallow copy with `copy.copy()`, exhausting the original, and then iterating over the copy can cause a segmentation fault. Shallow copying a `deepflatten` iterator should raise `TypeError` instead.

   ```python
   import copy
   from iteration_utilities import deepflatten

   df = deepflatten([1, 2, 3, 4])
   copy.copy(df)  # should raise TypeError
   ```

2. **Invalid arguments to `__setstate__()` are not properly validated**:
   Passing malformed state tuples to `deepflatten.__setstate__()` can lead to crashes when the iterator is subsequently advanced:
   - If `iteratorlist` is not a list or contains elements that are not iterators, `__setstate__()` should raise `TypeError` with a message mentioning `iteratorlist`.
   - If `currentdepth` is out of the valid range (too low or too high), `__setstate__()` should raise `ValueError` with a message mentioning `currentdepth`.
