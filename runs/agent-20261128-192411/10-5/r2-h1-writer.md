```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: edge with small dy (1 or 2), large dx (up to 10^4)
    # Point lies exactly on the edge, but due to floating point issues, 
    # intersection calculation may fail
    
    # Choose dy = 1 or 2
    dy = random.choice([1, 2])
    
    # Choose dx in [1, 10000]
    dx = random.randint(1, 10000)
    
    # Choose base coordinates in [-10000, 10000]
    base_x = random.randint(-10000, 10000 - dx)
    base_y = random.randint(-10000, 10000 - dy)
    
    # Point lies exactly on the edge: (base_x + t, base_y + s) where s/dy = t/dx
    # Choose t such that s = (t * dy) / dx is integer (so point is exactly on edge)
    # Let t = dx // g * k where g = gcd(dx, dy), but simpler: use t = dx, s = dy (endpoint)
    # Instead, use interior point: let t = dx // 2, but need s integer
    # Better: use t = dx, s = dy (vertex), but we want interior point
    
    # Use t = dx // 2 when dx even, else t = dx // 2 + 1, but ensure s integer
    # Actually, let's use the endpoint for simplicity: point = (base_x + dx, base_y + dy)
    # But that's a vertex. For edge case, use interior point with exact representation
    
    # Simpler: use horizontal edge (dy=0) is not allowed by construction (needs dy=1 or 2)
    # Use point at (base_x + dx//2, base_y + dy//2) but only if dy even and dx even
    
    # Instead, construct with exact rational: let t = dx, s = dy (vertex) is safe
    # But the hypothesis mentions point on edge, not necessarily vertex
    
    # Let's use: point = (base_x + dx, base_y + dy//2) when dy even
    # For dy=2: point = (base_x + dx, base_y + 1) which is on edge from (base_x, base_y) to (base_x+dx, base_y+2)
    # Check: parametric form: x = base_x + t*dx, y = base_y + t*2, t in [0,1]
    # For y = base_y + 1: t = 0.5, x = base_x + 0.5*dx
    # So point should be (base_x + dx//2, base_y + 1) if dx even, or (base_x + (dx-1)//2, base_y + 1) if dx odd
    
    # To ensure exact representation, use dx even
    if dx % 2 == 1:
        dx += 1
        if dx > 10000:
            dx = 10000
    
    # Now dx is even
    point_x = base_x + dx // 2
    point_y = base_y + 1  # since dy=2, this is midpoint
    
    # Build polygon: triangle with vertices (base_x, base_y), (base_x+dx, base_y+dy), (base_x, base_y+100)
    # This ensures the edge is part of the polygon boundary
    n = 3
    vertices = [
        (base_x, base_y),
        (base_x + dx, base_y + dy),
        (base_x, base_y + 100)
    ]
    
    # Format output
    data = f"{n} {point_x} {point_y}\n"
    for x, y in vertices:
        data += f"{x} {y}\n"
    
    # Ensure size constraints (no explicit byte limit given, but keep reasonable)
    assert len(data.encode()) <= 10000, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```