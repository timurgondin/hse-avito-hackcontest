```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    points = []
    # Generate grid-like points to maximize number of close pairs
    # Use sqrt(n) x sqrt(n) grid, slightly perturbed to ensure distinctness
    grid_size = int(math.ceil(math.sqrt(n)))
    step = 10000.0 / (grid_size - 1) if grid_size > 1 else 20000.0
    for i in range(grid_size):
        for j in range(grid_size):
            if len(points) >= n:
                break
            # Add small deterministic perturbation to ensure distinctness
            x = -10000.0 + i * step + (i * 7 + j * 13) * 1e-6
            y = -10000.0 + j * step + (i * 11 + j * 17) * 1e-6
            points.append((x, y))
    
    # Output
    print(n)
    for x, y in points:
        print(f"{x:.15g} {y:.15g}")

if __name__ == "__main__":
    main()
```