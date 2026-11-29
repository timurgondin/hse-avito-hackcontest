```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two blocks stacked vertically at z=h, covering full WxL base
    # Critical level z=h has full coverage, but mid-levels (h-0.5, h+0.5) don't
    W = random.randint(1, 8)
    L = random.randint(1, 8)
    h = random.randint(1, 5)
    
    # First block: (0, 0, 0, W, L, h)
    # Second block: (0, 0, h, W, L, 2*h)
    blocks = [
        (0, 0, 0, W, L, h),
        (0, 0, h, W, L, 2*h)
    ]
    
    # Build input string
    n = 2
    lines = [f"{n} {W} {L}"]
    for x1, y1, z1, x2, y2, z2 in blocks:
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```