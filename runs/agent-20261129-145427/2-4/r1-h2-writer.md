```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Deterministic grid: 35x35 = 1225 points, take first 1200
    # Shift to avoid origin and ensure distinctness
    points = []
    offset = 1000
    step = 200
    for i in range(35):
        for j in range(35):
            if len(points) >= n:
                break
            x = offset + i * step
            y = offset + j * step
            points.append((x, y))
        if len(points) >= n:
            break
    
    # Use seed to permute points deterministically (Fisher-Yates)
    import random
    rng = random.Random(seed)
    for i in range(n - 1, 0, -1):
        j = rng.randint(0, i)
        points[i], points[j] = points[j], points[i]
    
    # Output
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```