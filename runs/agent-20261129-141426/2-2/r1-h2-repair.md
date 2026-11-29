```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self, lo, hi):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return lo + (self.state % (hi - lo + 1))
    rng = RNG(seed)
    
    points = []
    used = set()
    while len(points) < n:
        x = rng.next(-10000, 10000)
        y = rng.next(-10000, 10000)
        key = (x, y)
        if key not in used:
            used.add(key)
            points.append((x, y))
    
    # Build graph: connect points with distance < 2R, for R just above optimal
    # Optimal R is half the minimal distance between two points of same color in optimal 2-coloring
    # For worst case, make graph almost complete when R is near optimal
    # We'll construct points on two close parallel lines to force large graph near threshold
    
    # Generate points on two parallel lines y=0 and y=eps, interleaved
    eps = 1e-7
    points = []
    for i in range(n):
        x = i * 2.0  # spacing 2
        if i % 2 == 0:
            points.append((x, 0.0))
        else:
            points.append((x, eps))
    
    # Output
    print(n)
    for x, y in points:
        print(f"{x:.10f} {y:.10f}")

if __name__ == "__main__":
    main()
```