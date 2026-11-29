```python
import sys
import random
import math

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 4 points forming a nearly-square with small perturbation
    # Base square: (0,0), (0,1), (1,0), (1,1)
    # Perturb last point: (1, 1 + eps) where eps is small non-zero
    eps = 1e-3 * (1 + 0.001 * (seed % 1000))  # small perturbation depending on seed
    
    points = [
        (0.0, 0.0),
        (0.0, 1.0),
        (1.0, 0.0),
        (1.0, 1.0 + eps)
    ]
    
    n = 4
    data = f"{n}\n"
    for x, y in points:
        data += f"{x:.10f} {y:.10f}\n"
    
    # Ensure output fits in constraints (very small test)
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```