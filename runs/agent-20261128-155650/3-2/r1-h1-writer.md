```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: all file names identical ("a")
    # This triggers O(n^3) behavior in buggy solutions that compute LCP naively
    n = 1000
    k = 10
    
    # Build file names: all "a" (minimal length, maximal repetition count)
    files = ["a"] * n
    
    # Build target sequence: alternate between first and last file to maximize
    # number of distinct transitions (though any sequence of length k=10 works)
    # Use alternating pattern to ensure we hit many different positions
    targets = []
    for i in range(k):
        targets.append(1 if i % 2 == 0 else n)
    
    # Construct input data
    data = f"{n}\n"
    data += "\n".join(files) + "\n"
    data += f"{k}\n"
    data += " ".join(map(str, targets)) + "\n"
    
    # Verify byte limit (problem doesn't specify strict limit, but keep reasonable)
    assert len(data.encode()) <= 10 * 1024 * 1024  # 10 MiB safety margin
    
    print(data, end='')

if __name__ == "__main__":
    main()
```