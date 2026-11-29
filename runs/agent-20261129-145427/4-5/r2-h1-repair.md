```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Generate valid test case: non-overlapping blocks
    # Use small W, L to ensure validity and fit constraints
    W = 4
    L = 4
    N = 3
    
    # Generate 3 non-overlapping blocks with same XY projection but different Z ranges
    # Block 1: z in [0, 3)
    # Block 2: z in [3, 6)
    # Block 3: z in [6, 9)
    # All have same XY projection [0,4)x[0,4)
    blocks = [
        (0, 0, 0, 4, 4, 3),
        (0, 0, 3, 4, 4, 6),
        (0, 0, 6, 4, 4, 9)
    ]
    
    # Output
    print(N, W, L)
    for b in blocks:
        print(*b)

if __name__ == "__main__":
    main()
```