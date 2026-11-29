```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Construction: equilateral triangle with side exactly 2*R*, where R* is optimal
    # Coordinates: (0,0), (2,0), (1, sqrt(3)) -> side length = 2
    # So optimal R* = 1.0, and at R=1.0, all pairwise distances = 2 = 2*R*
    # With correct logic: graph should have edges only when distance < 2R, so at R=1.0, no edges (distances=2 not < 2)
    # But wrong code uses <= 2R, so builds triangle graph (3 edges), finds no 2-coloring, reduces R incorrectly
    
    # Generate 3 points in equilateral triangle with side 2.0
    n = 3
    points = [
        (0, 0),
        (2, 0),
        (1, math.sqrt(3))
    ]
    
    # Format output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure within limits (problem says coordinates <= 10^4 by abs, n>=3 and <=1200)
    assert len(data.encode()) <= 1024, "Output too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```