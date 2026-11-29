```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two components - first is an odd cycle (non-bipartite), second is isolated vertices
    # At critical R, first component becomes disconnected (odd cycle edges appear), second remains isolated
    # When R slightly less than threshold, odd cycle appears -> graph not bipartite, but buggy solver
    # may return previous paint from successful R (larger R where graph was bipartite)
    
    # Build small odd cycle (triangle) + isolated points
    n = 4  # minimal: triangle + 1 isolated = 4 vertices
    
    # Coordinates: triangle with side slightly less than 2R, and isolated point far away
    # For triangle: place at (0,0), (d,0), (d/2, h) where d < 2R, h = sqrt(3)/2 * d
    # We want at R0: all edges present (d < 2R0), but graph non-bipartite (odd cycle)
    # At R < R0: some edges disappear, but buggy solver may not recompute paint correctly
    
    # Set d = 1.999999 so that at R=1.0, 2R=2.0 > d -> edge exists
    d = 1.999999
    h = (3**0.5)/2 * d
    
    points = [
        (0, 0),
        (d, 0),
        (d/2, h),
        (100, 100)  # isolated point
    ]
    
    # Ensure all coordinates are integers as per problem (round to integers)
    points = [(int(round(x)), int(round(y))) for x, y in points]
    
    # Adjust to make sure distances work as intended
    # Recompute with integer coords and check distances
    # For triangle: (0,0), (2,0), (1,1) -> sides: 2, sqrt(2), sqrt(2) -> not equilateral
    # Let's use (0,0), (2,0), (1,2) -> sides: 2, sqrt(5)≈2.236, sqrt(5)≈2.236
    # We want all sides < 2R, so set R=1.2 -> 2R=2.4, and max side sqrt(5)≈2.236 < 2.4
    
    points = [(0, 0), (2, 0), (1, 2), (100, 100)]
    
    # Verify: distances between first 3 points
    import math
    d12 = math.hypot(points[0][0]-points[1][0], points[0][1]-points[1][1])
    d13 = math.hypot(points[0][0]-points[2][0], points[0][1]-points[2][1])
    d23 = math.hypot(points[1][0]-points[2][0], points[1][1]-points[2][1])
    
    # All should be < 2.4 (for R=1.2), and > 2.0 to avoid being too close
    # sqrt(5)≈2.236, so yes
    
    # Output
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```