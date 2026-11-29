```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Construction for hypothesis 2: near-square with epsilon shift
    # 4 points: (0,0), (0,1), (1,0), (1,1+eps) with eps=1e-3
    # This makes optimal radius ≈ sqrt(2)/2, but no d/2 equals it exactly
    
    n = 4
    points = [
        (0, 0),
        (0, 1),
        (1, 0),
        (1, 1.001)
    ]
    
    # Format output exactly as required
    print(n)
    for x, y in points:
        print(f"{x} {y}")

if __name__ == "__main__":
    main()
```