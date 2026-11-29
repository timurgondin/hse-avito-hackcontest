```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    def rng():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        return seed
    
    # Generate N in [3, 1200]
    n = 3 + (rng() % 120)
    # Generate coordinates in [-10^4, 10^4]
    coords = []
    for _ in range(n):
        x = -10000 + (rng() % 20001)
        y = -10000 + (rng() % 20001)
        coords.append((x, y))
    
    # Build data string
    data = f"{n}\n"
    for x, y in coords:
        data += f"{x} {y}\n"
    
    # Ensure size constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 256 * 1024 * 1024, "Data too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```