```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    points = []
    # Generate points on a grid to maximize number of distinct distances
    # Use a grid of size ~35x35 to get ~1225 points, then trim to 1200
    grid_size = 35
    for i in range(grid_size):
        for j in range(grid_size):
            if len(points) < n:
                points.append((i * 100, j * 100))
    # Ensure all points are distinct (they are by construction)
    # Output
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```