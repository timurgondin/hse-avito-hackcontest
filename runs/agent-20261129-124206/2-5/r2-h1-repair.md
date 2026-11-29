```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    def next_int():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        return seed
    
    n = 1200
    coords = []
    for i in range(n):
        x = (next_int() % 20001) - 10000
        y = (next_int() % 20001) - 10000
        coords.append((x, y))
    
    # Build test: place points in two clusters far apart
    # First 600 points near (0, 0), next 600 near (10000, 0)
    # This maximizes the number of pairs with similar distances
    coords = []
    for i in range(600):
        x = (next_int() % 100) - 50
        y = (next_int() % 100) - 50
        coords.append((x, y))
    for i in range(600):
        x = 10000 + (next_int() % 100) - 50
        y = (next_int() % 100) - 50
        coords.append((x, y))
    
    # Output
    print(n)
    for x, y in coords:
        print(x, y)

if __name__ == "__main__":
    main()
```