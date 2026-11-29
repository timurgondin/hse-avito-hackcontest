```python
import sys

seed = int(sys.argv[1])
n = 200000
C = 1
data = f"1\n{n}\n{' '.join([str(C)] * n)}\n"
assert len(data.encode()) <= 1024 * 1024
print(data, end='')
```