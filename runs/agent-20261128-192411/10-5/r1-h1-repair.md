```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Generate a polygon with a point on an edge to trigger floating point issues
    # Use large coordinates to maximize floating point error potential
    n = 90000
    # Create a simple polygon: a long horizontal edge with point on it
    # Vertices: (0,0), (10000,0), (10000,10000), (0,10000) - a square
    # Add many points along the bottom edge to make n=90000
    # Place point on the bottom edge at (5000, 0)
    
    # Generate n-4 points along the bottom edge (y=0) from x=0 to x=10000
    points = []
    for i in range(n - 4):
        x = (10000 * i) // (n - 5) if n > 5 else 0
        points.append((x, 0))
    
    # Add the remaining corners
    points.append((10000, 10000))
    points.append((0, 10000))
    points.append((0, 0))
    
    # Point on the edge: (5000, 0)
    px, py = 5000, 0
    
    # Output
    data = f"{n} {px} {py}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    assert len(data.encode()) <= 256 * 1024 * 1024  # 256 MiB limit
    print(data, end='')

if __name__ == "__main__":
    main()
```