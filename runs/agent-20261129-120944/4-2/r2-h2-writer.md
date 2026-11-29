```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA on hypothesis 2: two blocks with adjacent z-intervals
    # Block 1: [0, 10] in z, covers (0,0)-(1,1) in xy
    # Block 2: [10, 20] in z, covers (0,0)-(1,1) in xy
    # W=1, L=1, so full coverage requires area=1, and each block alone gives coverage=1
    # But at z=10, if closing happens before opening, coverage temporarily drops to 0
    
    # To make it a minimal counterexample, we need:
    # - Only these two blocks (N=2)
    # - W=1, L=1 (so full coverage area = 1)
    # - Each block individually provides full coverage (area=1)
    # - At z=10, due to sorting (close before open), coverage dips to 0
    
    W, L = 1, 1
    N = 2
    
    # Block 1: (0,0,0,1,1,10)
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = 1, 1, 10
    
    # Block 2: (0,0,10,1,1,20)
    x3, y3, z3 = 0, 0, 10
    x4, y4, z4 = 1, 1, 20
    
    # Build input string
    data = f"{N} {W} {L}\n"
    data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    data += f"{x3} {y3} {z3} {x4} {y4} {z4}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 1024  # reasonable size limit
    
    print(data, end='')

if __name__ == "__main__":
    main()
```