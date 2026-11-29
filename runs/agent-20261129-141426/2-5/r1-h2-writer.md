```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 collinear points with exact distance 2R between adjacent ones
    # Optimal R = 1, but due to strict inequality in wrong solution, it may fail
    # Points: (0,0), (0,2), (0,4) — distances: 2 and 2 between adjacent, 4 between ends
    
    n = 3
    coords = [(0, 0), (0, 2), (0, 4)]
    
    # Output
    print(n)
    for x, y in coords:
        print(x, y)

if __name__ == "__main__":
    main()
```