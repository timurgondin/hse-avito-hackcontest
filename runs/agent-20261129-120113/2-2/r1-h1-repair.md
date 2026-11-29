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
    
    # Construct worst-case input: two clusters far apart
    # Cluster 1: 3 points in [0,0] to [1,1]
    # Cluster 2: 3 points in [100,100] to [101,101]
    # Total N=6 points
    n = 6
    points = []
    
    # Cluster 1: equilateral triangle with side ~1.0
    points.append((0.0, 0.0))
    points.append((1.0, 0.0))
    points.append((0.5, math.sqrt(3)/2))
    
    # Cluster 2: same triangle shifted to (100, 100)
    for x, y in points[-3:]:
        points.append((x + 100.0, y + 100.0))
    
    # Format output
    data = f"{n}\n"
    for x, y in points:
        data += f"{int(round(x))} {int(round(y))}\n"
    
    # Ensure size constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Output too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```