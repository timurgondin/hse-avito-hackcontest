```python
import sys

seed = int(sys.argv[1])
n = 4
root = 1
data = f"{n} {root}\n"
data += f"1 5 2 3 B\n"
data += f"2 3 null 4 B\n"
data += f"3 7 null null B\n"
data += f"4 6 null null R\n"
assert len(data.encode()) <= 1024
print(data)
```