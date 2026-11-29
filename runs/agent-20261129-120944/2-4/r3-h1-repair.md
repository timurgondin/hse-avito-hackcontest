```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self, lo, hi):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return lo + (self.state % (hi - lo + 1))
    
    rng = RNG(seed)
    n = 1200
    # Place all points in [0, 1] x [0, 1] to maximize edges in graph for any R >= 0.5
    coords = []
    for i in range(n):
        x = rng.next(0, 1000000) / 1000000.0
        y = rng.next(0, 1000000) / 1000000.0
        coords.append((x, y))
    
    # Build data string
    data = str(n) + "\n"
    for x, y in coords:
        data += f"{int(round(x * 1000))} {int(round(y * 1000))}\n"
    
    # Ensure size constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```