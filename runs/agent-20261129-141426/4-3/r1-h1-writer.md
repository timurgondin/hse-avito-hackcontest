```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two horizontal layers covering the whole base
    # Layer 1: 3 blocks (z in [1,2]) - will be found first by wrong solution
    # Layer 2: 2 blocks (z in [3,4]) - optimal solution
    W, L = 4, 4
    
    # Layer 1: 3 blocks (z in [1,2])
    # Block 1: covers [0,2]x[0,2] at z=[1,2]
    # Block 2: covers [2,4]x[0,2] at z=[1,2]
    # Block 3: covers [0,4]x[2,4] at z=[1,2]
    
    # Layer 2: 2 blocks (z in [3,4])
    # Block 4: covers [0,4]x[0,2] at z=[3,4]
    # Block 5: covers [0,4]x[2,4] at z=[3,4]
    
    # To ensure wrong solution finds layer 1 first, we make sure z1+0.5 for layer1 blocks < z1+0.5 for layer2 blocks
    # Layer1: z1=1 => z1+0.5=1.5
    # Layer2: z1=3 => z1+0.5=3.5
    
    n = 5
    blocks = [
        (0, 0, 1, 2, 2, 2),  # block 1
        (2, 0, 1, 4, 2, 2),  # block 2
        (0, 2, 1, 4, 4, 2),  # block 3
        (0, 0, 3, 4, 2, 4),  # block 4
        (0, 2, 3, 4, 4, 4),  # block 5
    ]
    
    # Output
    lines = [f"{n} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks, 1):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```