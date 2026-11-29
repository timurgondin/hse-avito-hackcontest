```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Generate points on parabola to ensure distinct distances
    coords = []
    for i in range(n):
        x = i * 10000 // (n - 1) if n > 1 else 0
        y = (i * i) % 100000000
        coords.append((x, y))
    
    # Output
    print(n)
    for x, y in coords:
        print(x, y)

if __name__ == "__main__":
    main()
```