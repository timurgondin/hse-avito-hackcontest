### Генератор 1
```python
import random
import sys
import time

random.seed(int(sys.argv[1]))

def correct_solution(n, px, py, points):
    x = [p[0] for p in points]
    y = [p[1] for p in points]
    
    if n == 1:
        if x[0] == px and y[0] == py:
            return True
        else:
            return False
    
    # Check if point is on edge
    for i in range(n):
        j = (i + 1) % n
        x1, y1 = x[i], y[i]
        x2, y2 = x[j], y[j]
        # Cross product = 0 means collinear
        a1 = (x2 - x1) * (py - y1) - (px - x1) * (y2 - y1)
        # Dot product <= 0 means point is between endpoints
        a2 = (x1 - px) * (x2 - px) + (y1 - py) * (y2 - py)
        if a1 == 0 and a2 <= 0:
            return True
    
    # Ray casting algorithm
    c = 0
    for i in range(n):
        j = (i + 1) % n
        x1, y1 = x[i], y[i]
        x2, y2 = x[j], y[j]
        if ((y1 > py) != (y2 > py)):
            a1 = (x2 - x1) * (py - y1) - (px - x1) * (y2 - y1)
            if y1 < y2 and a1 > 0:
                c += 1
            elif y1 > y2 and a1 < 0:
                c += 1
    
    return (c % 2) == 1

def wrong_solution(n, px, py, points):
    EPS = 1e-9
    is_inside = False
    
    for i in range(n):
        j = (i - 1) % n
        p1 = points[i]
        p2 = points[j]
        
        if p1[1] == py and p2[1] == py and min(p1[0], p2[0]) <= px <= max(p1[0], p2[0]):
            return True
        
        if (p1[1] < py and p2[1] >= py) or (p2[1] < py and p1[1] >= py):
            x_intersect = p1[0] + (py - p1[1]) * (p2[0] - p1[0]) / (p2[1] - p1[1])
            
            if abs(x_intersect - px) < EPS:
                return True
            
            if x_intersect > px:
                is_inside = not is_inside
    
    return is_inside

def generate_small_polygon():
    # Generate small polygons (n from 3 to 10) with coordinates in [-10, 10]
    n = random.randint(3, 10)
    points = []
    # Generate convex polygon first, then maybe perturb
    angles = sorted([random.random() * 2 * 3.14159 for _ in range(n)])
    radius = random.uniform(1, 5)
    cx, cy = random.randint(-5, 5), random.randint(-5, 5)
    for angle in angles:
        x = int(cx + radius * random.uniform(0.5, 1.5) * (0.5 + random.random()) * (2 * random.random() - 1))
        y = int(cy + radius * random.uniform(0.5, 1.5) * (0.5 + random.random()) * (2 * random.random() - 1))
        points.append((x, y))
    
    # Ensure simple polygon by sorting by angle around centroid
    cx = sum(p[0] for p in points) / n
    cy = sum(p[1] for p in points) / n
    import math
    points.sort(key=lambda p: math.atan2(p[1]-cy, p[0]-cx))
    
    return n, points

def generate_point_in_polygon(n, points):
    # Generate point inside polygon using barycentric coordinates or centroid
    cx = sum(p[0] for p in points) // n
    cy = sum(p[1] for p in points) // n
    # Try nearby points
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            px, py = cx + dx, cy + dy
            if 0 <= px <= 10 and 0 <= py <= 10:
                return px, py
    return cx, cy

def generate_point_on_edge(n, points):
    # Generate point on an edge
    i = random.randint(0, n-1)
    j = (i + 1) % n
    p1, p2 = points[i], points[j]
    t = random.randint(0, 10) / 10.0
    px = int(p1[0] * (1 - t) + p2[0] * t)
    py = int(p1[1] * (1 - t) + p2[1] * t)
    return px, py

def generate_point_outside(n, points):
    # Generate point outside polygon
    min_x = min(p[0] for p in points)
    max_x = max(p[0] for p in points)
    min_y = min(p[1] for p in points)
    max_y = max(p[1] for p in points)
    
    while True:
        px = random.randint(min_x - 5, max_x + 5)
        py = random.randint(min_y - 5, max_y + 5)
        if not (min_x <= px <= max_x and min_y <= py <= max_y):
            return px, py

start_time = time.time()
best = None

while time.time() - start_time < 1.5:
    n, points = generate_small_polygon()
    
    # Try different point types
    point_types = [
        lambda: generate_point_in_polygon(n, points),
        lambda: generate_point_on_edge(n, points),
        lambda: generate_point_outside(n, points),
        lambda: (random.randint(-10, 10), random.randint(-10, 10))
    ]
    
    for gen_point in point_types:
        px, py = gen_point()
        
        try:
            correct_ans = correct_solution(n, px, py, points)
            wrong_ans = wrong_solution(n, px, py, points)
            
            if correct_ans != wrong_ans:
                # Format output
                print(f"{n} {px} {py}")
                for p in points:
                    print(f"{p[0]} {p[1]}")
                sys.exit(0)
        except:
            pass

# Fallback: generate a known problematic case
# Case: point on horizontal edge
n = 3
points = [(0, 0), (10, 0), (5, 10)]
px, py = 5, 0  # on edge between (0,0) and (10,0)

print(f"{n} {px} {py}")
for p in points:
    print(f"{p[0]} {p[1]}")
```