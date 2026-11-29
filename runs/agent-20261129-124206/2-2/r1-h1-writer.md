```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: equilateral triangle with side exactly 2R*, where R* is optimal radius
    # Coordinates: (0,0), (2,0), (1, sqrt(3)) -> side length = 2
    # So optimal R* = 1, because distance between any two towers = 2 = 2R*
    # With two colors, we can color them as 1,2,1 (or 1,2,2) and towers of same color are not adjacent
    # But if the checker uses <= 2R instead of < 2R, it will consider all pairs as connected at R=1,
    # forming a triangle (odd cycle), and incorrectly report no 2-coloring exists
    
    # To make it robust, we add a 4th point slightly perturbed to avoid degeneracies
    # but still keep the critical property
    
    # Generate 3 points in equilateral triangle with side 2.0
    points = [(0.0, 0.0), (2.0, 0.0), (1.0, math.sqrt(3))]
    
    # Add a 4th point to make N=4 (as in example) but ensure it doesn't break the critical property
    # Place it far away so it doesn't interfere with the triangle
    points.append((10.0, 10.0))
    
    n = 4
    
    # Output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure we're within reasonable size limits (problem says coordinates <= 10^4, N<=1200)
    assert len(data.encode()) <= 1024, "Test too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```