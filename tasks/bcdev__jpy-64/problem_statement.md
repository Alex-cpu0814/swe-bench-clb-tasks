Java interface types don't include methods of extended interfaces

Reproduce:

```
>>> OI = jpy.get_type('java.io.ObjectInput')
>>> dir(OI)
['__class__', '__delattr__', ..., '__str__', '__subclasshook__', 
 'available', 'close', 'equals', 'getClass', 'hashCode', 'notify', 'notifyAll',
 'read', 'readObject', 'skip', 'toString', 'wait']
```

See that I am missing most methods of `java.io.DataInput`
