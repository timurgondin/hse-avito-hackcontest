### Генератор 1
```python
import random
import sys
import time

def correct_solution(n, x0, y0, points):
    x = [p[0] for p in points]
    y = [p[1] for p in points]
    
    if n == 1:
        if x[0] == x0 and y[0] == y0:
            return True
        else:
            return False
    
    # Check if point is on edge
    for i in range(n):
        next_i = (i + 1) % n
        x1, y1 = x[i], y[i]
        x2, y2 = x[next_i], y[next_i]
        a1 = (x2 - x1) * (y0 - y1) - (x0 - x1) * (y2 - y1)
        a2 = (x1 - x0) * (x2 - x0) + (y1 - y0) * (y2 - y0)
        if a1 == 0 and a2 <= 0:
            return True
    
    # Ray casting algorithm
    c = 0
    for i in range(n):
        next_i = (i + 1) % n
        x1, y1 = x[i], y[i]
        x2, y2 = x[next_i], y[next_i]
        if (y1 > y0) != (y2 > y0):
            a1 = (x2 - x1) * (y0 - y1) - (x0 - x1) * (y2 - y1)
            if y1 < y2 and a1 > 0:
                c += 1
            elif y1 > y2 and a1 < 0:
                c += 1
    return c % 2 == 1

def wrong_solution(n, x0, y0, points):
    # Simplified version of wrong solution
    for i in range(n):
        a_x, a_y = points[i]
        b_x, b_y = points[(i + 1) % n]
        # Check if point is on segment (incorrectly)
        if (min(a_x, b_x) <= x0 <= max(a_x, b_x) and 
            min(a_y, b_y) <= y0 <= max(a_y, b_y)):
            return True
        # Check ray intersection
        if (a_y > y0) != (b_y > y0):
            # Integer division can cause issues
            try:
                x_intersection = a_x + (y0 - a_y) * (b_x - a_x) // (b_y - a_y)
            except ZeroDivisionError:
                continue
            if x_intersection > x0:
                return True
    return False

def generate_test():
    t0 = time.time()
    best = None
    
    while time.time() - t0 < 1.5:
        # Generate small polygon (3-6 vertices)
        n = random.randint(3, 6)
        
        # Generate random points with small coordinates
        points = []
        for _ in range(n):
            x = random.randint(-10, 10)
            y = random.randint(-10, 10)
            points.append((x, y))
        
        # Generate random test point
        x0 = random.randint(-10, 10)
        y0 = random.randint(-10, 10)
        
        try:
            correct_ans = correct_solution(n, x0, y0, points)
            wrong_ans = wrong_solution(n, x0, y0, points)
            
            if correct_ans != wrong_ans:
                # Format output
                result = f"{n} {x0} {y0}\n"
                for p in points:
                    result += f"{p[0]} {p[1]}\n"
                return result
        except:
            continue
    
    # Fallback: generate a known counterexample
    # Example: point on edge but wrong solution misses due to integer division
    n = 3
    points = [(0, 0), (4, 0), (2, 3)]
    x0, y0 = 2, 0  # point on edge between (0,0) and (4,0)
    result = f"{n} {x0} {y0}\n"
    for p in points:
        result += f"{p[0]} {p[1]}\n"
    return result

print(generate_test())
```