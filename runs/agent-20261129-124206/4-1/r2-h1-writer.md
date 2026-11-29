```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: two blocks touching at z=5, non-overlapping in XY
    # Block 1: [0, 0, 0, 10, 5, 5]  -> covers z in [0,5], area=50
    # Block 2: [0, 5, 5, 10, 10, 10] -> covers z in [5,10], area=50
    # At z=5 exactly: both blocks contribute, total area = 50+50 = 100 = W*L
    # But at z=4.999: only block1 (50), at z=5.001: only block2 (50)
    # Wrong code checking only z1+0.5=2.5, z2-0.5=4.5 for block1 and z1+0.5=5.5, z2-0.5=9.5 for block2
    # will miss z=5 where full coverage occurs
    
    W, L = 10, 10
    N = 2
    
    # Block 1: (0,0,0) to (10,5,5)
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = 10, 5, 5
    block1 = f"{x1} {y1} {z1} {x2} {y2} {z2}"
    
    # Block 2: (0,5,5) to (10,10,10)
    x1, y1, z1 = 0, 5, 5
    x2, y2, z2 = 10, 10, 10
    block2 = f"{x1} {y1} {z1} {x2} {y2} {z2}"
    
    data = f"{N} {W} {L}\n{block1}\n{block2}"
    assert len(data.encode()) <= 1024  # safe bound
    
    print(data)

if __name__ == "__main__":
    main()
```