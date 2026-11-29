```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: equilateral triangle with side exactly 2R*, where R* is optimal
    # Points: (0,0), (2,0), (1, sqrt(3)) -> all pairwise distances = 2
    # So optimal R* = 1, and valid coloring exists: [1,2,1] or [2,1,2]
    # With <= 2R comparison, graph becomes K3 (all edges present), DFS finds odd cycle, WA
    
    # To make it robust for any seed, we scale and rotate slightly
    n = 3
    base_side = 2.0
    # Add small random perturbation to avoid exact degeneracy but keep distances ~2R*
    angle = random.uniform(0, 2 * math.pi)
    scale = random.uniform(0.999999, 1.000001)
    
    points = []
    # Original equilateral triangle
    p0 = (0.0, 0.0)
    p1 = (base_side, 0.0)
    p2 = (base_side / 2, base_side * math.sqrt(3) / 2)
    
    # Apply rotation and scaling
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    for x, y in [p0, p1, p2]:
        x_new = scale * (x * cos_a - y * sin_a)
        y_new = scale * (x * sin_a + y * cos_a)
        points.append((round(x_new, 6), round(y_new, 6)))
    
    # Ensure no two points are too close (avoid floating point issues)
    for i in range(n):
        for j in range(i+1, n):
            dx = points[i][0] - points[j][0]
            dy = points[i][1] - points[j][1]
            dist = math.sqrt(dx*dx + dy*dy)
            # Keep distances close to 2.0 (within 0.001 tolerance)
            if abs(dist - 2.0) > 0.001:
                # Fallback to exact triangle if perturbation broke it
                points = [(0.0, 0.0), (2.0, 0.0), (1.0, math.sqrt(3))]
                break
    
    # Build output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x:.6f} {y:.6f}\n"
    
    # Ensure output size is reasonable (well under any limit)
    assert len(data.encode()) <= 1024, "Output too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```