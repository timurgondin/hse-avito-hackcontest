```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self, lo=0, hi=10**9):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return lo + (self.state % (hi - lo + 1))
    rng = RNG(seed)
    
    # Build worst-case for TLE: large W, L, many blocks with full XY coverage
    W, L = 10000, 10000
    N = 100000
    
    # Generate N non-overlapping blocks stacked by Z with identical XY projection
    # Each block: [0, W] x [0, L] x [z1, z2], with z2 - z1 = 1
    blocks = []
    z = 0
    for i in range(N):
        z1 = z
        z2 = z + 1
        z = z2 + rng.next(0, 1000000)  # ensure no overlap
        blocks.append((0, 0, z1, W, L, z2))
    
    # Format output
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Ensure size <= 2.5 MB (256 MiB is memory limit, but input size is typically < 10 MB)
    assert len(data.encode('utf-8')) <= 2_500_000, "Input too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```