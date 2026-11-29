```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 4 points in a square, optimal R = sqrt(2)/2 ≈ 0.70710678...
    # We'll perturb the square slightly to create a case where lb and rb differ
    # due to floating point rounding, making rb slightly larger than optimal.
    
    # Base square: (0,0), (1,0), (1,1), (0,1) — diagonal = sqrt(2), so optimal R = sqrt(2)/2
    # We'll scale and shift slightly to create a tricky case
    
    # Generate 4 points forming a near-square where optimal R is very close to a boundary
    # where the graph transitions from bipartite to non-bipartite
    base = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    
    # Add small perturbation to make the optimal R slightly less than sqrt(2)/2
    # but such that binary search might converge to rb > lb due to floating point
    eps = 1e-7
    points = []
    for x, y in base:
        dx = random.uniform(-eps, eps)
        dy = random.uniform(-eps, eps)
        points.append((x + dx, y + dy))
    
    # Add more points to reach N=1200 (max) for worst-case TLE scenario
    # but keep the critical 4 points for the construction
    n = 1200
    while len(points) < n:
        x = random.uniform(-10000, 10000)
        y = random.uniform(-10000, 10000)
        # Ensure no duplicate points
        if all(abs(x - px) > 1e-9 or abs(y - py) > 1e-9 for px, py in points):
            points.append((x, y))
    
    # Build input
    data = f"{n}\n"
    for x, y in points:
        data += f"{x:.10f} {y:.10f}\n"
    
    # Ensure we don't exceed any byte limit (problem doesn't specify, but keep reasonable)
    assert len(data.encode()) <= 256 * 1024 * 1024  # well under 256 MiB
    
    print(data, end='')

if __name__ == "__main__":
    main()
```