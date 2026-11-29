```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: polygon with many vertices on one line (edge)
    # where point lies exactly on the edge but double precision fails
    
    # Choose base parameters
    a = 10000
    b = 10000
    k = 9999
    d = 2
    s = 1
    
    # Point on the edge: (a + k//2, b + s) = (10000 + 4999, 10000 + 1) = (14999, 10001)
    px, py = a + k // 2, b + s
    
    # Build polygon: start at (a, b), go to (a+k, b+d), then back to (a, b) with many intermediate points
    # to make N large (up to 90000) while keeping edge on line y = b + (d/k)*x
    # We'll create a polygon with many vertices on the same edge to maximize test effectiveness
    
    # Create N vertices: first vertex (a, b), last vertex (a, b), middle vertices on the edge
    N = 90000
    vertices = []
    
    # Add first vertex
    vertices.append((a, b))
    
    # Add many points on the edge from (a, b) to (a+k, b+d)
    # Use rational steps to ensure points lie exactly on the line
    for i in range(1, N-1):
        # x = a + i * k // (N-2), y = b + i * d // (N-2)
        # But to ensure exactness, use parametric form with common denominator
        # Use i * k // (N-2) but ensure integer coordinates
        x = a + (i * k) // (N - 2)
        y = b + (i * d) // (N - 2)
        vertices.append((x, y))
    
    # Add closing vertex (same as first)
    vertices.append((a, b))
    
    # Build output
    data_lines = []
    data_lines.append(f"{N} {px} {py}")
    for x, y in vertices:
        data_lines.append(f"{x} {y}")
    
    data = "\n".join(data_lines) + "\n"
    
    # Verify size constraint (256 MiB = 256 * 1024 * 1024 bytes)
    assert len(data.encode()) <= 256 * 1024 * 1024
    
    print(data, end='')

if __name__ == '__main__':
    main()
```