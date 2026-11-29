```python
import sys

seed = int(sys.argv[1])
n = 200000
c = 1
t = 1

data = f"{t}\n{n}\n"
data += " ".join(str(c) for _ in range(n)) + "\n"

assert len(data.encode()) <= 2 * 1024 * 1024
print(data, end="")
```