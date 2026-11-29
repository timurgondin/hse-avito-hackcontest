```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # construction: WA case for hypothesis 1
    # level z=1: needs 2 blocks (A,B), level z=3: needs 1 block (C)
    # blocks: A(0,0,0,5,10,2), B(5,0,0,10,10,2), C(0,0,2,10,10,4)
    # W=L=10, N=3
    
    W = 10
    L = 10
    N = 3
    
    # Block 1: (0,0,0,5,10,2)
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = 5, 10, 2
    block1 = f"{x1} {y1} {z1} {x2} {y2} {z2}"
    
    # Block 2: (5,0,0,10,10,2)
    x1, y1, z1 = 5, 0, 0
    x2, y2, z2 = 10, 10, 2
    block2 = f"{x1} {y1} {z1} {x2} {y2} {z2}"
    
    # Block 3: (0,0,2,10,10,4)
    x1, y1, z1 = 0, 0, 2
    x2, y2, z2 = 10, 10, 4
    block3 = f"{x1} {y1} {z1} {x2} {y2} {z2}"
    
    data = f"{N} {W} {L}\n{block1}\n{block2}\n{block3}\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```