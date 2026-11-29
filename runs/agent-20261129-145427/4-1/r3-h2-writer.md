```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 2: WA due to early exit on first full-coverage level
    # Three blocks: B1 and B2 cover bottom layer (z=0..1), B3 covers top layer (z=1..2)
    # Bottom layer needs 2 blocks (B1+B2), top layer needs 1 block (B3)
    # Correct answer: 1 (using B3), but wrong solution stops at bottom layer and returns 2
    
    # Use small dimensions to fit constraints and make it easy to verify
    W = 10
    L = 10
    
    # Block 1: left half of bottom layer (z=0..1)
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = 5, L, 1
    b1 = (x1, y1, z1, x2, y2, z2)
    
    # Block 2: right half of bottom layer (z=0..1)
    x1, y1, z1 = 5, 0, 0
    x2, y2, z2 = W, L, 1
    b2 = (x1, y1, z1, x2, y2, z2)
    
    # Block 3: full coverage of top layer (z=1..2)
    x1, y1, z1 = 0, 0, 1
    x2, y2, z2 = W, L, 2
    b3 = (x1, y1, z1, x2, y2, z2)
    
    # Randomize block order to avoid trivial patterns
    blocks = [b1, b2, b3]
    random.shuffle(blocks)
    
    # Output
    n = 3
    lines = [f"{n} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks, 1):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```