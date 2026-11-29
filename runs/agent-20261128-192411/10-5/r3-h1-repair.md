```python
import sys

def main():
    seed = int(sys.argv[1])
    # Generate a valid test case with point on edge using integer arithmetic
    # Construction: long horizontal edge with point on it
    # To avoid floating point issues, use integer coordinates only
    
    # Use a long horizontal edge where point lies exactly on it
    # Edge from (0, 0) to (90000, 0), point at (45000, 0)
    # But N <= 90000, so create N-2 other vertices to form a valid polygon
    
    n = 90000
    # Create a polygon that is essentially a very thin rectangle
    # Vertices: (0,0), (10000,0), (10000,1), (9999,1), (9999,0), (9998,0), (9998,1), ...
    # But simpler: create a polygon that goes right along y=0, then up, then left along y=1, then down
    
    # Actually, let's create a polygon with many collinear points on the x-axis
    # Start at (0,0), then (1,0), (2,0), ..., (k,0), then (k,1), (k-1,1), ..., (0,1), back to (0,0)
    # This forms a thin rectangle
    
    # For maximum N=90000, we can do:
    # First part: (0,0), (1,0), (2,0), ..., (44999,0)  -> 45000 points
    # Then: (44999,1), (44998,1), ..., (0,1)            -> 45000 points
    # Total: 90000 points
    
    # Point: (22500, 0) lies on the edge between (22499,0) and (22500,0)
    
    # But we need exactly n vertices, so adjust
    half = n // 2
    vertices = []
    
    # Bottom edge: (0,0), (1,0), ..., (half-1, 0)
    for i in range(half):
        vertices.append((i, 0))
    
    # Top edge: (half-1, 1), (half-2, 1), ..., (0, 1)
    for i in range(half - 1, -1, -1):
        vertices.append((i, 1))
    
    # Point on bottom edge
    px = half // 2
    py = 0
    
    # Output
    print(f"{n} {px} {py}")
    for x, y in vertices:
        print(f"{x} {y}")

if __name__ == "__main__":
    main()
```