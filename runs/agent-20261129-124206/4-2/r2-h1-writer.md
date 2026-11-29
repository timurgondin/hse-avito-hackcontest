```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 1: two blocks with full XY-projection (W*L) but non-overlapping Z-intervals
    # Example: block1: [0,0,0,W,L,5], block2: [0,0,5,W,L,10]
    # Correct answer: NO (no single z-level covered by both blocks)
    # Wrong solution might think ans == W*L is sufficient and output YES with 1 block
    
    # Generate W, L in reasonable range (<= 10^4)
    W = random.randint(100, 1000)
    L = random.randint(100, 1000)
    
    # Two blocks with full XY coverage but disjoint Z-intervals
    z_split = random.randint(1, 1000000000)
    z1 = z_split
    z2 = z_split + random.randint(1, 1000000000)
    
    # Block 1: [0, 0, 0, W, L, z1]
    # Block 2: [0, 0, z1, W, L, z2]
    
    n = 2
    data = f"{n} {W} {L}\n"
    data += f"0 0 0 {W} {L} {z1}\n"
    data += f"0 0 {z1} {W} {L} {z2}\n"
    
    # Ensure data size is reasonable (under typical limits)
    assert len(data.encode()) <= 1024 * 1024  # 1 MB max
    print(data, end='')

if __name__ == '__main__':
    main()
```