```python
import sys

seed = int(sys.argv[1])
n = 1000
k = 10
files = ["a"] * n
# Generate valid sequence of distinct file indices (1-based)
# Since all files have same name, any permutation is valid
indices = list(range(1, n+1))
# Deterministic permutation using seed
for i in range(n-1, 0, -1):
    seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
    j = seed % (i+1)
    indices[i], indices[j] = indices[j], indices[i]
a = indices[:k]

data = f"{n}\n" + "\n".join(files) + f"\n{k}\n{' '.join(map(str, a))}\n"
assert len(data.encode()) <= 256 * 1024 * 1024
print(data)
```