```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 10**6
    # Build worst-case for buggy merge sort with incorrect boundary calculation
    # Construction: array of 1..n (increasing sequence)
    # This triggers the bug where merge is called with wrong indices causing O(n^2) behavior
    data = f"{n}\n" + " ".join(str(i) for i in range(1, n + 1))
    assert len(data.encode()) <= 256 * 1024 * 1024  # 256 MiB limit
    print(data)

if __name__ == "__main__":
    main()
```