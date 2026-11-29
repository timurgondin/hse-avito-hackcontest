```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 points where two are exactly at distance 2R, third far away
    # R = 1, so distance between first two points = 2
    # To avoid floating point issues, use integer coordinates
    # Points: (0,0), (2,0), (1000,1000)
    n = 3
    points = [(0, 0), (2, 0), (1000, 1000)]
    
    # Output
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```