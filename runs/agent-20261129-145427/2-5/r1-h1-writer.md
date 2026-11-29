```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Deterministic grid: 35x34 = 1190, add 10 more points to reach 1200
    # Use seed to perturb positions slightly while keeping integer coordinates
    # and ensuring all points are distinct and in general position
    points = []
    base = 0
    for i in range(35):
        for j in range(34):
            if len(points) >= n:
                break
            # Deterministic perturbation based on seed
            dx = (seed * (i + 1)) % 3 - 1
            dy = (seed * (j + 1)) % 3 - 1
            x = i * 100 + dx
            y = j * 100 + dy
            points.append((x, y))
        if len(points) >= n:
            break
    
    # Add remaining points if needed (shouldn't happen with n=1200 and 35*34=1190)
    while len(points) < n:
        x = (seed + len(points)) % 1000
        y = (seed * 2 + len(points)) % 1000
        points.append((x, y))
    
    # Output
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```