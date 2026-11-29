```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 collinear points on y=0: (0,0), (0,d), (0,2d)
    # d = 2 + eps, eps small positive to make optimal R = d/2 = 1 + eps/2
    # Due to floating point errors, lb may be slightly less than optimal R
    # causing graph to miss edges needed for proper 2-coloring check
    
    # Use d = 2 + 1e-15 as per hypothesis
    eps = 1e-15
    d = 2.0 + eps
    
    # Generate 3 points: (0,0), (0,d), (0,2d)
    points = [(0, 0), (0, d), (0, 2*d)]
    
    n = 3
    print(n)
    for x, y in points:
        print(f"{x:.15f} {y:.15f}")

if __name__ == "__main__":
    main()
```