```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 10**6
    # Deterministic worst-case for recursive merge sort with slicing:
    # Use alternating pattern that maximizes merge operations and copies.
    # A known worst-case is a "bit-reversal" permutation or a sequence
    # that forces maximum merging at each level. Here we use a simple
    # construction: [n//2, 0, n//2+1, 1, n//2+2, 2, ...]
    # This creates many interleaved subsequences requiring many comparisons/copies.
    data = []
    for i in range(n // 2):
        data.append(str(n // 2 + i))
        data.append(str(i))
    if n % 2 == 1:
        data.append(str(n // 2 + n // 2))
    # Ensure all numbers are in [-10^9, 10^9]
    # Our construction produces values in [0, n-1] which is safe.
    result = f"{n}\n{' '.join(data)}\n"
    assert len(result.encode()) <= 256 * 1024 * 1024  # memory limit check
    sys.stdout.write(result)

if __name__ == "__main__":
    main()
```