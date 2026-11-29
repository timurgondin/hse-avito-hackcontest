```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 points on a line: (0,0), (2R,0), (R, eps)
    # Optimal R = 1, so points: (0,0), (2,0), (1, 1e-7)
    # For R=1: dist(0,0)-(2,0)=2 => 2R=2, so they should NOT conflict (strict < 2R)
    # But buggy solution uses <= 2R and will add edge, causing conflict
    
    R_opt = 1.0
    eps = 1e-7
    
    n = 3
    points = [(0, 0), (2, 0), (1, eps)]
    
    # Output
    lines = [str(n)]
    for x, y in points:
        lines.append(f"{x} {y}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```