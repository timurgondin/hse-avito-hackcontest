```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: three blocks where level z=1.5 needs only 1 block,
    # but level z=0.5 needs 2 blocks. A wrong solution stops at first full coverage (z=0.5).
    # We'll make W=10, L=10, and construct blocks as described.
    
    W, L = 10, 10
    # Block 1: (0,0,0) to (5,L,1)  -> covers left half at z in [0,1)
    # Block 2: (5,0,0) to (W,L,1)  -> covers right half at z in [0,1)
    # Block 3: (0,0,1) to (W,L,2)  -> covers full at z in [1,2)
    
    # To avoid integer coordinates issues, use exact integer bounds as per input format.
    # z1=0, z2=1 for first two; z1=1, z2=2 for third.
    
    n = 3
    blocks = [
        (0, 0, 0, 5, L, 1),
        (5, 0, 0, W, L, 1),
        (0, 0, 1, W, L, 2)
    ]
    
    # Output
    lines = [f"{n} {W} {L}"]
    for b in blocks:
        lines.append(" ".join(map(str, b)))
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```