```python
import sys

seed = int(sys.argv[1])
n = 1000
k = 10
file_name = "a" * 2000
files = [file_name] * n
# Generate a valid sequence of file indices (1-based, within [1, n])
# Use deterministic pseudo-random based on seed
a = []
cur = 1
for i in range(k):
    cur = (cur * 1103515245 + 12345) % (1 << 31)
    idx = (cur // 65536) % n + 1
    a.append(idx)

data = f"{n}\n" + "\n".join(files) + f"\n{k}\n{' '.join(map(str, a))}\n"
assert len(data.encode('utf-8')) <= 256 * 1024 * 1024
print(data)
```