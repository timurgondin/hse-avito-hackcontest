```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: three collinear points on y-axis: (0,0), (0,d), (0,2d)
    # d must be integer to satisfy validator's integer coordinates requirement
    # Choose d such that optimal R = d/2, and d is even to avoid fractional R
    # Use d = 2 * k where k is small integer to keep coordinates within bounds
    k = random.randint(1, 5000)
    d = 2 * k
    
    n = 3
    points = [(0, 0), (0, d), (0, 2 * d)]
    
    # Output
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == '__main__':
    main()
```