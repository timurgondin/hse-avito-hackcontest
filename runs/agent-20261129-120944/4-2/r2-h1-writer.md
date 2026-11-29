```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: n=2, W=1, L=1
    # Block 1: (0,0,0,1,1,100) -> covers z in [0,100]
    # Block 2: (0,0,100,1,1,200) -> covers z in [100,200]
    # Minimal covering requires both blocks (z in (100,200) needs block 2)
    # But if events are sorted by z-coordinate, block 2's start event (z=100) comes after block 1's end event (z=100)
    # So first n=2 events are: block1_start (z=0), block1_end (z=100)
    # The algorithm stops after processing first n=2 events, missing block2_start (z=100)
    
    n = 2
    W = 1
    L = 1
    
    # Generate blocks with z-coordinates that cause the described issue
    # Block 1: low z-range, block 2: high z-range but needed for coverage
    z1_start = 0
    z1_end = 100
    z2_start = 100
    z2_end = 200
    
    # Ensure blocks don't overlap (they share a face at z=100, which is allowed)
    blocks = [
        (0, 0, z1_start, 1, 1, z1_end),
        (0, 0, z2_start, 1, 1, z2_end)
    ]
    
    # Build output
    data = f"{n} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 1024  # reasonable size limit
    
    print(data.strip())

if __name__ == "__main__":
    main()
```