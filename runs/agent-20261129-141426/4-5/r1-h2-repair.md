```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for TLE: N=10^5, all blocks have non-zero area, z-coordinates distinct
    # Use integer coordinates: z1 = 2*i, z2 = 2*i+1 to ensure distinct z-ranges
    N = 100000
    W = 10000
    L = 10000
    
    # Generate blocks: each block is 1x1 in xy-plane, placed at (i, i) for i in [0, N-1]
    # This ensures no overlap (blocks are disjoint)
    blocks = []
    for i in range(N):
        x1 = i % W
        y1 = i % L
        x2 = x1 + 1
        y2 = y1 + 1
        z1 = 2 * i
        z2 = 2 * i + 1
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Build output
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Validate size constraint (256 MiB = 268435456 bytes)
    assert len(data.encode()) <= 268435456
    
    print(data, end='')

if __name__ == "__main__":
    main()
```