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
    
    # Build worst-case for TLE: all blocks at z in [0,1], projections tile WxL
    N = 100000
    W, L = 10000, 10000
    
    # Generate N non-overlapping rectangles that tile W x L
    # Use horizontal strips: each block is 1 unit tall in y, W wide in x
    blocks = []
    y_start = 0
    for i in range(N):
        y_end = y_start + (L // N) + (1 if i < L % N else 0)
        if y_end > L:
            y_end = L
        # Ensure non-zero area and coverage
        x1, y1, z1 = 0, y_start, 0
        x2, y2, z2 = W, y_end, 1
        blocks.append((x1, y1, z1, x2, y2, z2))
        y_start = y_end
        if y_start >= L:
            break
    
    # Adjust N to actual number of blocks generated
    N = len(blocks)
    
    # Format output
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Ensure size limit (256 MiB = 268435456 bytes)
    assert len(data.encode()) <= 268435456, "Output too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```