```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for hypothesis 2: points on a line with minimal distance d
    # Optimal R = d/2, and at R = d/2 only one edge exists in the graph
    # Slightly above d/2 adds another edge, changing bipartiteness
    
    # Generate 3 points on a line: (0,0), (d,0), (2d,0)
    # d will be chosen such that R = d/2 is critical
    d = 10000  # large enough to avoid floating point issues but within bounds
    points = [(0, 0), (d, 0), (2 * d, 0)]
    
    # Add more points to reach N=1200 (max allowed) while keeping minimal distance d
    # Place them far away so they don't interfere with the critical pair
    n = 1200
    while len(points) < n:
        # Place points on a circle of radius 10^5 to avoid interference
        angle = random.random() * 2 * 3.141592653589793
        r = 100000 + random.random() * 10000
        x = int(r * random.choice([-1, 1]) * abs(random.gauss(0, 1)))
        y = int(r * random.choice([-1, 1]) * abs(random.gauss(0, 1)))
        # Ensure distinctness and distance from existing points
        if all((x - px)**2 + (y - py)**2 > d**2 for px, py in points):
            points.append((x, y))
    
    # Output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure output fits in memory limits (256 MiB)
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```