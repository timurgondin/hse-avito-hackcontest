```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: A covers left half [0, W/2) x [0, L) on z in [0, 2)
    #               B covers right half [W/2, W) x [0, L) on z in [0, 2)
    #               C covers whole [0, W) x [0, L) on z in [2, 3)
    # Minimal covering layer is (2,3) with 1 block (C), but inside blocks (z=0.5,1.5) need 2 blocks
    
    W = 10000
    L = 10000
    N = 3
    
    # Block A: left half, z in [0, 2)
    x1a, y1a, z1a = 0, 0, 0
    x2a, y2a, z2a = W // 2, L, 2
    
    # Block B: right half, z in [0, 2)
    x1b, y1b, z1b = W // 2, 0, 0
    x2b, y2b, z2b = W, L, 2
    
    # Block C: whole base, z in [2, 3)
    x1c, y1c, z1c = 0, 0, 2
    x2c, y2c, z2c = W, L, 3
    
    # Output
    data = f"{N} {W} {L}\n"
    data += f"{x1a} {y1a} {z1a} {x2a} {y2a} {z2a}\n"
    data += f"{x1b} {y1b} {z1b} {x2b} {y2b} {z2b}\n"
    data += f"{x1c} {y1c} {z1c} {x2c} {y2c} {z2c}\n"
    
    assert len(data.encode()) <= 1024  # safe bound
    print(data, end='')

if __name__ == "__main__":
    main()
```