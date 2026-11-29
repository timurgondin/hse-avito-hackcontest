```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two blocks stacked vertically at same (x,y) projection
    # First: [0,0,0] - [W,L,5], second: [0,0,5] - [W,L,10]
    # This triggers the bug: at z=5, end of first and start of second have same z
    # If end processed before start, coverage drops to 0 temporarily, causing wrong mx
    
    W = random.randint(1, 5)
    L = random.randint(1, 5)
    N = 2
    
    # Ensure non-overlapping blocks (they touch at z=5 but don't intersect in 3D)
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = W, L, 5
    x3, y3, z3 = 0, 0, 5
    x4, y4, z4 = W, L, 10
    
    # Randomize which block comes first in input to increase chance of triggering bug
    if random.random() < 0.5:
        block1 = (x1, y1, z1, x2, y2, z2)
        block2 = (x3, y3, z3, x4, y4, z4)
    else:
        block1 = (x3, y3, z3, x4, y4, z4)
        block2 = (x1, y1, z1, x2, y2, z2)
    
    data = f"{N} {W} {L}\n"
    data += f"{block1[0]} {block1[1]} {block1[2]} {block1[3]} {block1[4]} {block1[5]}\n"
    data += f"{block2[0]} {block2[1]} {block2[2]} {block2[3]} {block2[4]} {block2[5]}\n"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```