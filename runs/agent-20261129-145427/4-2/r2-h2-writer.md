```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 2: two blocks stacked vertically at same z=5
    # Block 1: [0,0,0] to [W,L,5], Block 2: [0,0,5] to [W,L,10]
    # With W=L=5 (small values), and ensure z2 of first == z1 of second
    
    W = L = 5
    N = 2
    
    # Block 1: z1=0, z2=5
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = W, L, 5
    block1 = f"{x1} {y1} {z1} {x2} {y2} {z2}"
    
    # Block 2: z1=5, z2=10 (same z2 as block1's z2, but z1=5)
    x1, y1, z1 = 0, 0, 5
    x2, y2, z2 = W, L, 10
    block2 = f"{x1} {y1} {z1} {x2} {y2} {z2}"
    
    data = f"{N} {W} {L}\n{block1}\n{block2}\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```