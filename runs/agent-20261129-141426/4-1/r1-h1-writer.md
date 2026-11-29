```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: two blocks where z1+0.5 falls between them
    # Block 1: very high (z1 = 10^9 - 1, z2 = 10^9)
    # Block 2: low (z1 = 0, z2 = 1)
    # W = L = 1 to ensure only vertical connectivity matters
    W, L = 1, 1
    n = 2
    
    # First block: high up
    x1, y1, z1 = 0, 0, 10**9 - 1
    x2, y2, z2 = 1, 1, 10**9
    
    # Second block: at the bottom
    x3, y3, z3 = 0, 0, 0
    x4, y4, z4 = 1, 1, 1
    
    # Output
    lines = [f"{n} {W} {L}"]
    lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    lines.append(f"{x3} {y3} {z3} {x4} {y4} {z4}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```