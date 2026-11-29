```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 collinear points with distances exactly 2R between neighbors
    # For R=1, points at (0,0), (0,2), (0,4) give distances 2, 2, 4
    # This should expose the strict inequality bug in correct()
    
    # Use small integer coordinates to satisfy constraints
    n = 3
    points = [(0, 0), (0, 2), (0, 4)]
    
    # Output
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```