```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two blocks stacked exactly at z=5, forming full coverage at z=5
    # First block: [0,0,0,10,10,5], second: [0,0,5,10,10,10]
    # W=10, L=10, N=2
    W, L = 10, 10
    N = 2
    
    # Generate blocks with exact z-boundary alignment
    # Block 1: z1=0, z2=5
    # Block 2: z1=5, z2=10
    blocks = [
        (0, 0, 0, 10, 10, 5),
        (0, 0, 5, 10, 10, 10)
    ]
    
    # Build test data
    lines = [f"{N} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```