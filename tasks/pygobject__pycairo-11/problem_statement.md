base object life time tied to wrapper instead of cairo object

This crashes.

```
def test_surface_destroy_before_context():
    surface = cairo.PDFSurface(io.BytesIO(), 1, 1)
    ctx = cairo.Context(surface)
    del surface
    ctx.paint()
```

the file object gets destroyed when the surface wrapper dies. The wrapped surface is still alive through the ref taken by the context. Calling paint invokes the write callback which crashes with the dead file object.

Solutions:
* Keep a ref on the wrapper when creating a context
* Stop using the base object thing and use set_user_data to keep things alive.
