```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 2: near-square with slight perturbation
    # Base square: (0,0), (0,1), (1,0), (1,1), but with epsilon perturbation
    eps = 1e-3 + (seed % 1000) * 1e-7  # small perturbation to avoid exact symmetry
    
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
    
    # Ensure output fits constraints (no byte limit specified, but keep it small)
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```