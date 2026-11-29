```python
import sys

seed = int(sys.argv[1])
n = 200000
a = list(range(n, 0, -1))

data = "1\n200000\n" + " ".join(map(str, a))
assert len(data.encode()) <= 256 * 1024 * 1024
print(data)
```