```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis 2: 3 collinear points with small perturbation
    # Optimal R = d/2 where d is the minimal distance between points on the same color
    # After binary search, lb may be slightly less than optimal R due to rounding
    # causing invalid coloring to be accepted during check but fail validation
    
    # Generate d = 2 + epsilon where epsilon is tiny (1e-14)
    d = 2.0 + 1e-14
    
    # Three collinear points: (0,0), (0,d), (0,2d)
    # With small random perturbation to avoid exact collinearity issues
    eps = 1e-12
    points = [
        (0.0 + random.uniform(-eps, eps), 0.0 + random.uniform(-eps, eps)),
        (0.0 + random.uniform(-eps, eps), d + random.uniform(-eps, eps)),
        (0.0 + random.uniform(-eps, eps), 2*d + random.uniform(-eps, eps))
    ]
    
    n = 3
    lines = [str(n)]
    for x, y in points:
        # Convert to integer representation with small fractional part
        # Multiply by 1e6 and round to get integer coordinates as per problem constraints
        xi = int(round(x * 1e6))
        yi = int(round(y * 1e6))
        lines.append(f"{xi} {yi}")
    
    data = "\n".join(lines) + "\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```