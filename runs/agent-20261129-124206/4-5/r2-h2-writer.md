```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two blocks that together cover the entire base in interval (z1_end, z2_start)
    # Block 1: [0, 5] x [0, 10] x [0, 5]  -> covers bottom half
    # Block 2: [5, 10] x [0, 10] x [5, 10] -> covers top half
    # In interval z ∈ (5, 5) doesn't exist, so adjust:
    # Block 1: [0, 5] x [0, 10] x [0, 4]
    # Block 2: [5, 10] x [0, 10] x [6, 10]
    # Then in interval z ∈ (4, 6) both blocks are present and together cover full 10x10 base
    
    W, L = 10, 10
    N = 2
    
    # Block 1: left half, z in [0, 4]
    x1_1, y1_1, z1_1 = 0, 0, 0
    x2_1, y2_1, z2_1 = 5, 10, 4
    
    # Block 2: right half, z in [6, 10]
    x1_2, y1_2, z1_2 = 5, 0, 6
    x2_2, y2_2, z2_2 = 10, 10, 10
    
    # Ensure no overlap: z2_1=4 < z1_2=6
    data = f"{N} {W} {L}\n"
    data += f"{x1_1} {y1_1} {z1_1} {x2_1} {y2_1} {z2_1}\n"
    data += f"{x1_2} {y1_2} {z1_2} {x2_2} {y2_2} {z2_2}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 1024  # reasonable limit
    
    print(data)

if __name__ == "__main__":
    main()
```