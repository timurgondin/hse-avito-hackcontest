```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    points = []
    # Generate points on a grid to maximize number of distinct distances
    # Use sqrt(n) x sqrt(n) grid, but ensure n points exactly
    size = int(math.ceil(math.sqrt(n)))
    for i in range(size):
        for j in range(size):
            if len(points) < n:
                # Spread points to maximize distances and avoid coincidences
                x = i * 10000 // (size - 1) if size > 1 else 0
                y = j * 10000 // (size - 1) if size > 1 else 0
                points.append((x, y))
    
    # Adjust to ensure all points are distinct (they are by construction)
    # Output
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```