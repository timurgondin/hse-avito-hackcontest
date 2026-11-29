```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two groups
    # Group 1: 3 collinear points with distances 1,1,2 (so max distance=2, min non-zero=1)
    # Group 2: equilateral triangle with side 1.5 (all edges < 2R when R > 0.75)
    # Choose R = 0.8 so 2R = 1.6 > 1.5 (edges in triangle) but 2R = 1.6 < 2 (longest edge in group1)
    
    # Build group1: points at (0,0), (1,0), (2,0)
    g1 = [(0, 0), (1, 0), (2, 0)]
    
    # Build group2: equilateral triangle with side 1.5, shifted to avoid overlap
    # Height = 1.5 * sqrt(3)/2 ≈ 1.299
    h = 1.5 * (3**0.5) / 2
    g2 = [(5, 0), (6.5, 0), (5.75, h)]
    
    points = g1 + g2
    n = len(points)
    
    # R = 0.8, so 2R = 1.6
    # Edges in group2: all sides = 1.5 < 1.6 → edges exist → triangle (odd cycle)
    # Edges in group1: max distance = 2 > 1.6, min non-zero = 1 < 1.6
    #   distances: (0,0)-(1,0)=1 < 1.6 → edge, (1,0)-(2,0)=1 < 1.6 → edge, (0,0)-(2,0)=2 > 1.6 → no edge
    #   → group1 forms path of length 2 (bipartite)
    
    R = 0.8
    
    # Format output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure output fits constraints (no byte limit specified, but N ≤ 1200, coords ≤ 10^4)
    assert len(data.encode()) <= 1024 * 1024  # well under 256 MiB
    
    print(data.strip())

if __name__ == "__main__":
    main()
```