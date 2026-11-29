```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: W=L=4, N=4
    # Block 1: [0,4]×[0,2]×[0,1]
    # Block 2: [0,4]×[2,4]×[0,1]
    # Block 3: [0,2]×[0,4]×[1,2]
    # Block 4: [2,4]×[0,4]×[1,2]
    
    W, L = 4, 4
    N = 4
    
    # Generate blocks with slight random perturbations to avoid exact duplicates
    # but preserve the key property: in layer z in (1,2), blocks 3 and 4 together cover full area
    # while block 3 alone covers only half, and blocks 1,2 cover full area in layer z in (0,1)
    
    # Block 1: bottom layer, full width, half height
    x1_1 = 0
    y1_1 = 0
    z1_1 = 0
    x2_1 = W
    y2_1 = L // 2  # 2
    z2_1 = 1
    
    # Block 2: bottom layer, full width, other half height
    x1_2 = 0
    y1_2 = L // 2  # 2
    z1_2 = 0
    x2_2 = W
    y2_2 = L
    z2_2 = 1
    
    # Block 3: top layer, half width, full height
    x1_3 = 0
    y1_3 = 0
    z1_3 = 1
    x2_3 = W // 2  # 2
    y2_3 = L
    z2_3 = 2
    
    # Block 4: top layer, other half width, full height
    x1_4 = W // 2  # 2
    y1_4 = 0
    z1_4 = 1
    x2_4 = W
    y2_4 = L
    z2_4 = 2
    
    # Add tiny random perturbations to coordinates to avoid degenerate cases
    eps = 1e-6
    blocks = [
        (x1_1 + random.uniform(0, eps), y1_1 + random.uniform(0, eps), z1_1 + random.uniform(0, eps),
         x2_1 - random.uniform(0, eps), y2_1 - random.uniform(0, eps), z2_1 - random.uniform(0, eps)),
        (x1_2 + random.uniform(0, eps), y1_2 + random.uniform(0, eps), z1_2 + random.uniform(0, eps),
         x2_2 - random.uniform(0, eps), y2_2 - random.uniform(0, eps), z2_2 - random.uniform(0, eps)),
        (x1_3 + random.uniform(0, eps), y1_3 + random.uniform(0, eps), z1_3 + random.uniform(0, eps),
         x2_3 - random.uniform(0, eps), y2_3 - random.uniform(0, eps), z2_3 - random.uniform(0, eps)),
        (x1_4 + random.uniform(0, eps), y1_4 + random.uniform(0, eps), z1_4 + random.uniform(0, eps),
         x2_4 - random.uniform(0, eps), y2_4 - random.uniform(0, eps), z2_4 - random.uniform(0, eps))
    ]
    
    # Build output
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        # Convert to integers by scaling and rounding, but keep structure
        # Since original coordinates are integers, and perturbations are tiny, floor/ceil appropriately
        x1_i, y1_i, z1_i = int(round(x1)), int(round(y1)), int(round(z1))
        x2_i, y2_i, z2_i = int(round(x2)), int(round(y2)), int(round(z2))
        data += f"{x1_i} {y1_i} {z1_i} {x2_i} {y2_i} {z2_i}\n"
    
    # Ensure output fits in constraints
    assert len(data.encode()) <= 1024  # Well under any reasonable limit
    print(data.strip())

if __name__ == "__main__":
    main()
```