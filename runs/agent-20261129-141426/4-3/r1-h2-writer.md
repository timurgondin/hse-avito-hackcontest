```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: all blocks have z2 < z1 of some block (e.g., all z2=0, z1=1)
    # This triggers the IndexError in the described bug: lst_end[l2+1] when l2 = n-1
    # We create n blocks with z2=0, and one block with z1=1, z2=2
    # Then for i=0.5, all lst_end elements are > 0.5, so binsearch gives l2=n-1, r2=n
    # and lst_end[l2+1] = lst_end[n] causes IndexError
    
    n = random.randint(1, 8)
    W = random.randint(1, 10)
    L = random.randint(1, 10)
    
    blocks = []
    
    # Generate n blocks with z2=0 (so z1 < z2 = 0 is impossible, set z1=-1, z2=0)
    # But constraints say z1 >= 0, so set z1=0, z2=0 is invalid (z1 < z2 required)
    # Instead: set z1=0, z2=1 for all n blocks, and one more block with z1=2, z2=3
    # Then for i=1.5, all first n blocks have z2=1 < 1.5, so they won't be in lst_end
    # But we need all lst_end elements > i, so reverse: all blocks have z2=0, but that's invalid
    
    # Correct construction: all blocks have small z2, and we test with i slightly above max(z2)
    # But i must be integer? No, i is z-coordinate of potential layer, can be fractional
    
    # Let's create n blocks with z2 = 0 (impossible due to z1 < z2 and z1 >= 0)
    # So set z1=0, z2=1 for all n blocks, and set i=0.5
    # Then for binsearch on lst_end (sorted by z2), all z2=1 > 0.5, so l2=n-1, r2=n
    # and lst_end[l2+1] = lst_end[n] is out of bounds (lst_end has indices 0..n-1)
    
    for i in range(n):
        x1 = random.randint(0, W-1)
        y1 = random.randint(0, L-1)
        x2 = random.randint(x1+1, W)
        y2 = random.randint(y1+1, L)
        z1 = 0
        z2 = 1
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Ensure non-overlapping: place blocks in disjoint areas
    # For simplicity, use non-overlapping by construction: each block in its own cell
    # But with small W,L, just try to avoid overlap by checking
    # For n<=8 and W,L<=10, we can place them sequentially
    blocks = []
    for i in range(n):
        x1 = (i * 2) % W
        y1 = 0
        x2 = min(x1 + 2, W)
        y2 = L
        z1 = 0
        z2 = 1
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Build input string
    lines = [f"{n} {W} {L}"]
    for block in blocks:
        lines.append(" ".join(map(str, block)))
    
    data = "\n".join(lines) + "\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```