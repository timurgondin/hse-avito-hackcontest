```python
import sys

seed = int(sys.argv[1])
A = 10**9
B = 10**9 - 1
data = f"{A}\n{B}\n"
assert len(data.encode()) <= 20
print(data, end='')
```