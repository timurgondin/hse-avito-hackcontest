```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self, m=10**9+7):
            self.state = (self.state * 1103515245 + 12345) % m
            return self.state
    rng = RNG(seed)
    
    n = 1000
    k = 10
    
    # Generate filenames: all same length 2000, differ only in last char
    base = 'a' * 1999
    filenames = []
    for i in range(n):
        c = chr(ord('a') + (i % 26))
        filenames.append(base + c)
    
    # Generate sequence of k distinct file indices (1-indexed)
    indices = []
    used = set()
    for _ in range(k):
        while True:
            idx = rng.next() % n + 1
            if idx not in used:
                used.add(idx)
                indices.append(idx)
                break
    
    # Build input
    data = []
    data.append(str(n))
    data.extend(filenames)
    data.append(str(k))
    data.append(' '.join(map(str, indices)))
    
    result = '\n'.join(data)
    assert len(result.encode('utf-8')) <= 256 * 1024 * 1024
    print(result)

if __name__ == '__main__':
    main()
```