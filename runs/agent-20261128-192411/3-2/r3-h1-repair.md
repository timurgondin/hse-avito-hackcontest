```python
import sys

seed = int(sys.argv[1])
n = 1000
k = 10
file_name = "a" * 2000
files = [file_name] * n
a = [1] * k

data = f"{n}\n" + "\n".join(files) + f"\n{k}\n" + " ".join(map(str, a)) + "\n"
assert len(data.encode()) <= 256 * 1024 * 1024
print(data, end="")
```