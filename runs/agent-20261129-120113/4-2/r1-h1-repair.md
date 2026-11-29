```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    rng = RNG(seed)
    
    # Generate worst-case input for TLE: many blocks with same z-interval, but only one valid path
    # This triggers the bug: algorithm stops early due to wrong loop bounds
    N = 100000
    W, L = 10000, 10000
    
    # Create N blocks: first N-1 blocks have disjoint y-ranges, last block completes coverage
    # All blocks have same z-interval [0, 1] so they can be connected vertically
    # But only the last block covers the missing y-gap
    
    data = []
    data.append(f"{N} {W} {L}")
    
    # First block: covers [0, 1] in x, [0, 9999] in y, [0, 1] in z
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = 1, 9999, 1
    data.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    # Next N-2 blocks: each covers [i, i+1] in x, [0, 1] in y, [0, 1] in z for i=1..N-2
    for i in range(1, N-1):
        x1 = i
        y1 = 0
        z1 = 0
        x2 = i+1
        y2 = 1
        z2 = 1
        data.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    # Last block: covers [N-1, N] in x, [0, 10000] in y, [0, 1] in z
    x1 = N-1
    y1 = 0
    z1 = 0
    x2 = N
    y2 = 10000
    z2 = 1
    data.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    result = "\n".join(data)
    assert len(result.encode()) <= 256 * 1024 * 1024
    print(result)

if __name__ == "__main__":
    main()
```