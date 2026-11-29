```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 points where distance between first two is exactly 2, third far away
    # R_opt = 1, but if binary search stops at rb = 1 + eps, and graph built with <= 2*rb,
    # then edge between first two points exists (dist=2 <= 2*(1+eps)), forcing them same color,
    # violating constraint: need dist >= 2*R - 2e-6 => 2 >= 2*(1+eps) - 2e-6 => false for small eps
    
    # Use integer coords: (0,0), (2,0), (100,100)
    n = 3
    points = [(0, 0), (2, 0), (100, 100)]
    
    # Output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```