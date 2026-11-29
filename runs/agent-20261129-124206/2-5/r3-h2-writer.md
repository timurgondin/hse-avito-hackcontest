```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 4 points forming a nearly-square with small perturbation
    # Base square: (0,0), (0,1), (1,0), (1,1)
    # Perturb last point: (1, 1 + eps) where eps is small non-zero
    eps = 1e-3 * (1 + 0.1 * (seed % 10))  # vary slightly by seed
    points = [(0.0, 0.0), (0.0, 1.0), (1.0, 0.0), (1.0, 1.0 + eps)]
    
    n = 4
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure output length constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Output too long"
    print(data, end='')

if __name__ == "__main__":
    main()
```