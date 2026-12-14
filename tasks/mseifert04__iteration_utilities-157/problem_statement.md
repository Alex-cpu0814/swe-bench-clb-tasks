`repr()` on self-referential `ItemIdxKey` and `Seen` instances causes infinite recursion

When an `ItemIdxKey` or `Seen` instance contains a reference to itself, calling `repr()` fails with infinite recursion instead of returning a bounded recursive representation.

Example:

```python
from iteration_utilities import ItemIdxKey, Seen

iik = ItemIdxKey(10, 2)
iik.item = [iik]
repr(iik)  # should return 'ItemIdxKey(item=[ItemIdxKey(...)], idx=2)'

s = Seen()
s.contains_add([s])
repr(s)    # should return 'Seen(set(), seenlist=[[Seen(...)]])' (or 'Seen(set([]), seenlist=[[Seen(...)]])' on Python 2)
```

Expected behavior:
`repr()` on `ItemIdxKey` and `Seen` should handle self-referential objects safely without infinite recursion or memory leaks, using `ItemIdxKey(...)` and `Seen(...)` as placeholders for recursive occurrences.
