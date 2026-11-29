```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: 3 blocks
    # Two low blocks (z1=0, z2=2) covering left and right halves (5x10 each)
    # One high block (z1=2, z2=4) covering full base (10x10)
    # W=10, L=10, N=3
    
    W, L = 10, 10
    N = 3
    
    # Block 1: left half, low (z1=0, z2=2)
    x1_1, y1_1, z1_1 = 0, 0, 0
    x2_1, y2_1, z2_1 = 5, L, 2
    
    # Block 2: right half, low (z1=0, z2=2)
    x1_2, y1_2, z1_2 = 5, 0, 0
    x2_2, y2_2, z2_2 = W, L, 2
    
    # Block 3: full base, high (z1=2, z2=4)
    x1_3, y1_3, z1_3 = 0, 0, 2
    x2_3, y2_3, z2_3 = W, L, 4
    
    # Randomize order of blocks to avoid predictable pattern
    blocks = [
        (x1_1, y1_1, z1_1, x2_1, y2_1, z2_1),
        (x1_2, y1_2, z1_2, x2_2, y2_2, z2_2),
        (x1_3, y1_3, z1_3, x2_3, y2_3, z2_3)
    ]
    random.shuffle(blocks)
    
    # Build output
    lines = [f"{N} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks, 1):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```