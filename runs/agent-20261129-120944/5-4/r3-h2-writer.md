```python
import sys

seed = int(sys.argv[1])
n = 200000
c = 1
data = f"1\n{n}\n{' '.join([str(c)] * n)}\n"
assert len(data.encode()) <= 2 * 1024 * 1024
print(data, end='')
```