```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: low z-level needs 3 blocks, higher z-level needs only 2 blocks
    # W x L = 4x4 area
    W, L = 4, 4
    
    # Level 1 (z=0..2): three blocks that together cover the whole 4x4 area
    # Block 1: covers left half (0,0,0)-(2,4,2)
    # Block 2: covers middle-right (2,0,0)-(3,4,2)
    # Block 3: covers rightmost (3,0,0)-(4,4,2)
    # All three needed at z=0..2 to cover full area
    
    # Level 2 (z=2..4): two blocks that together cover the whole 4x4 area
    # Block 4: covers left 3/4 (0,0,2)-(3,4,4)
    # Block 5: covers rightmost (3,0,2)-(4,4,4)
    # Only two needed at z=2..4 to cover full area
    
    # Ensure blocks don't intersect (they don't: blocks 1-3 at z in [0,2], blocks 4-5 at z in [2,4])
    # But note: block 3 and 4 both touch z=2 plane, but their interiors don't overlap (z-intervals [0,2] and [2,4] only touch at boundary)
    
    n = 5
    blocks = [
        (0, 0, 0, 2, 4, 2),   # block 1
        (2, 0, 0, 3, 4, 2),   # block 2
        (3, 0, 0, 4, 4, 2),   # block 3
        (0, 0, 2, 3, 4, 4),   # block 4
        (3, 0, 2, 4, 4, 4)    # block 5
    ]
    
    # Output
    lines = [f"{n} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks, 1):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```