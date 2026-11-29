```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: 
    # Level [0,1): blocks 1 and 2 (each 1x2, total area=4), need 2 blocks
    # Level [1,2): block 3 (2x2, area=4), need 1 block
    # So minimal is 1 block at level [1,2)
    
    # Let's randomize coordinates slightly while preserving structure
    W = L = 2
    # Block 1: [0,1]x[0,2]x[0,1]
    x1_1 = 0
    y1_1 = 0
    z1_1 = 0
    x2_1 = 1
    y2_1 = 2
    z2_1 = 1
    
    # Block 2: [1,2]x[0,2]x[0,1]
    x1_2 = 1
    y1_2 = 0
    z1_2 = 0
    x2_2 = 2
    y2_2 = 2
    z2_2 = 1
    
    # Block 3: [0,2]x[0,2]x[1,2]
    x1_3 = 0
    y1_3 = 0
    z1_3 = 1
    x2_3 = 2
    y2_3 = 2
    z2_3 = 2
    
    # Randomize slightly within constraints (keep non-overlapping and structure)
    # Add small random perturbations to coordinates but keep integer and non-overlapping
    # For safety, keep exact values from construction
    blocks = [
        (x1_1, y1_1, z1_1, x2_1, y2_1, z2_1),
        (x1_2, y1_2, z1_2, x2_2, y2_2, z2_2),
        (x1_3, y1_3, z1_3, x2_3, y2_3, z2_3)
    ]
    
    # Output
    N = 3
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Ensure output fits in memory limits (very small test)
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```