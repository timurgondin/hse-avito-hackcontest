```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: point inside AABB of an edge but not on the edge
    # Edge from (0,0) to (2,2), point (1,0) is in AABB [0,2]x[0,2] but not on segment
    # Build triangle: (0,0), (2,2), (0,2) - convex polygon
    # Point (1,0) is outside triangle but inside AABB of first edge
    
    # Randomize slightly while preserving construction
    base_x = random.randint(-5, 5)
    base_y = random.randint(-5, 5)
    
    # Edge vector (dx, dy) where dx, dy > 0 to avoid horizontal/vertical issues
    dx = random.randint(2, 4)
    dy = random.randint(2, 4)
    
    # Points of polygon
    a = (base_x, base_y)
    b = (base_x + dx, base_y + dy)
    c = (base_x, base_y + dy)
    
    # Point inside AABB of edge AB but not on AB
    # AABB: [a.x, b.x] x [a.y, b.y]
    # Choose point with y = a.y (bottom edge of AABB) but x not on line AB
    # Line AB: y = (dy/dx)*x => at y = a.y, x should be a.x for point on AB
    # So pick x = a.x + dx//2, y = a.y (bottom of AABB)
    px = base_x + dx // 2
    py = base_y
    
    # Ensure point is not on AB: check if (px - a.x)*dy != (py - a.y)*dx
    # Since py = a.y, this becomes (px - a.x)*dy != 0 => true because dx>=2, px != a.x
    
    n = 3
    data = f"{n} {px} {py}\n{a[0]} {a[1]}\n{b[0]} {b[1]}\n{c[0]} {c[1]}\n"
    
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```