```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: equilateral triangle with side exactly 2R*, where R* is optimal power
    # Points: (0,0), (2,0), (1, sqrt(3)) -> all pairwise distances = 2
    # So optimal R* = 1, and valid coloring exists: [1,2,1] (no two same colors within <2R=2)
    # But if code uses <= 2R for edges, then all pairs become connected -> K3 -> not bipartite
    
    # To make it robust and avoid floating point issues, we use exact coordinates
    # and ensure distances are exactly 2.0 (within floating point precision)
    
    n = 3
    points = [(0, 0), (2, 0), (1, math.sqrt(3))]
    
    # Verify distances are ~2.0
    d01 = math.hypot(points[0][0]-points[1][0], points[0][1]-points[1][1])
    d02 = math.hypot(points[0][0]-points[2][0], points[0][1]-points[2][1])
    d12 = math.hypot(points[1][0]-points[2][0], points[1][1]-points[2][1])
    
    # Ensure we have the exact construction (within floating point tolerance)
    assert abs(d01 - 2.0) < 1e-9 and abs(d02 - 2.0) < 1e-9 and abs(d12 - 2.0) < 1e-9
    
    # Build test data
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Output the test
    print(data, end='')

if __name__ == "__main__":
    main()
```