```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: W = L = 10, two horizontal layers at different z-levels
    # Layer 1: [0,5) in z, needs 3 blocks (e.g., three 5x10x5 blocks along Y)
    # Layer 2: [5,10) in z, needs 2 blocks (two 10x5x5 blocks side by side)
    # This demonstrates that the minimal number of blocks is achieved at higher z
    
    W, L = 10, 10
    N = 5
    
    # Layer 1: z in [0,5), three blocks covering full width but split in y
    # Block 1: x in [0,5), y in [0,10), z in [0,5)
    # Block 2: x in [5,10), y in [0,5), z in [0,5)
    # Block 3: x in [5,10), y in [5,10), z in [0,5)
    blocks = [
        (0, 0, 0, 5, 10, 5),  # block 1
        (5, 0, 0, 10, 5, 5),  # block 2
        (5, 5, 0, 10, 10, 5)  # block 3
    ]
    
    # Layer 2: z in [5,10), two blocks covering full width and height
    # Block 4: x in [0,10), y in [0,5), z in [5,10)
    # Block 5: x in [0,10), y in [5,10), z in [5,10)
    blocks.extend([
        (0, 0, 5, 10, 5, 10),   # block 4
        (0, 5, 5, 10, 10, 10)   # block 5
    ])
    
    # Output
    lines = [f"{N} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks, 1):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```