zstd.Error: Decompression error: Destination buffer is too small (when compressed input has multiple Frames)
I'm learning about the zstd format, and I crafted a simple "hello world" file. It consists of two Frames, each containing one Raw (uncompressed) Block of data. The first contains "hello\n", the second, "world\n". As far as I can tell, my file is valid, and it can be extracted successfully using the `zstd` command-line too, however the python library fails with the error: `zstd.Error: Decompression error: Destination buffer is too small`.

See below:

```python
import zstd
import os

data = bytes.fromhex("28b52ffd200631000068656c6c6f0a28b52ffd2006310000776f726c640a")

with open("test.zst", "wb") as f:
	f.write(data)

os.system("zstd -cd test.zst")  # works, prints "hello\nworld\n"

print(zstd.decompress(data))  # zstd.Error: Decompression error: Destination buffer is too small
```
