```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    rng = RNG(seed)
    
    n = 1000
    k = 10
    
    # Generate file names: all same to trigger worst case for TLE solution
    # but must be unique per problem statement -> use slight variation
    filenames = []
    base = "a" * 2000
    for i in range(n):
        # Make minimal unique change to avoid duplicates
        # Use last character to differentiate
        ch = chr(ord('a') + (i % 26))
        filenames.append(base[:-1] + ch)
    
    # Generate sequence of k files to edit
    seq = []
    for _ in range(k):
        seq.append(rng.next() % n + 1)
    
    # Build input
    data = []
    data.append(str(n))
    data.extend(filenames)
    data.append(str(k))
    data.append(" ".join(map(str, seq)))
    
    result = "\n".join(data)
    assert len(result.encode('utf-8')) <= 256 * 1024 * 1024  # 256 MiB limit
    print(result)

if __name__ == "__main__":
    main()
```