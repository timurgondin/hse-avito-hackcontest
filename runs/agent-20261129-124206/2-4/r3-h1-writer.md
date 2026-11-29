```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Construction from hypothesis: 3 collinear points with distance d between neighbors
    # Optimal R = d/2, distance between first and third = 2d = 2R
    # Using d=2 (even integer) gives R=1.0, distance 2.0 = 2R
    # Points: (0,0), (0,2), (0,4) -> distances: 2, 2, 4 (between first and third)
    # With <= 2R=2, graph has edge between 1st and 3rd, creating triangle (odd cycle)
    # With < 2R=2, only edges between neighbors, graph is bipartite
    
    # Randomize slightly while preserving construction properties
    # Use seed to vary the orientation and position while keeping collinearity
    import random
    random.seed(seed)
    
    # Base configuration: 3 points on a line with spacing d=2
    d = 2
    # Random rotation angle
    angle = random.uniform(0, 2 * math.pi)
    cos_a, sin_a = math.cos(angle), math.sin(angle)
    
    # Random translation
    tx = random.randint(-1000, 1000)
    ty = random.randint(-1000, 1000)
    
    # Original points: (0,0), (0,2), (0,4)
    points = [(0, 0), (0, 2), (0, 4)]
    
    # Apply rotation and translation
    rotated_points = []
    for x, y in points:
        # Rotate around origin then translate
        xr = x * cos_a - y * sin_a + tx
        yr = x * sin_a + y * cos_a + ty
        rotated_points.append((xr, yr))
    
    # Format output
    n = 3
    data_lines = [str(n)]
    for x, y in rotated_points:
        # Format coordinates to avoid floating point issues
        # Use integer representation when possible, otherwise float with 6 decimals
        if abs(x - round(x)) < 1e-9 and abs(y - round(y)) < 1e-9:
            data_lines.append(f"{int(round(x))} {int(round(y))}")
        else:
            data_lines.append(f"{x:.6f} {y:.6f}")
    
    data = "\n".join(data_lines) + "\n"
    
    # Ensure output fits in constraints (no explicit byte limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```