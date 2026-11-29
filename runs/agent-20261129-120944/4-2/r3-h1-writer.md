```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: n=2, W=1, L=1
    # Block 1: (0,0,0,1,1,100) -> covers z in [0,100)
    # Block 2: (0,0,100,1,1,200) -> covers z in [100,200)
    # Minimal covering requires both blocks (z in (100,200)), but first n=2 events
    # (opening of block1 and closing of block1) happen before opening of block2
    
    n = 2
    W = 1
    L = 1
    
    # Generate blocks with z-intervals that force the algorithm to miss the solution
    # if it only considers first n events in sorted list
    z1_start = random.randint(0, 10)
    z1_end = z1_start + random.randint(50, 100)
    z2_start = z1_end + random.randint(0, 10)
    z2_end = z2_start + random.randint(50, 100)
    
    # Block 1: (0,0,z1_start,1,1,z1_end)
    # Block 2: (0,0,z2_start,1,1,z2_end)
    
    blocks = [
        (0, 0, z1_start, 1, 1, z1_end),
        (0, 0, z2_start, 1, 1, z2_end)
    ]
    
    # Build input
    data = f"{n} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks, 1):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 1024  # reasonable size limit
    
    print(data.strip())

if __name__ == "__main__":
    main()
```