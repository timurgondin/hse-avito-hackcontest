```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    class RNG:
        def __init__(self, seed):
            self.state = seed
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
        def rand(self, a, b):
            return a + (self.next() % (b - a + 1))
    
    rng = RNG(seed)
    
    # Generate n=1200 points in general position
    n = 1200
    points = []
    used = set()
    while len(points) < n:
        x = rng.rand(-10000, 10000)
        y = rng.rand(-10000, 10000)
        key = (x, y)
        if key not in used:
            used.add(key)
            points.append((x, y))
    
    # Build worst-case scenario: points arranged so that at optimal R,
    # the graph is dense (many edges), forcing many DFS calls
    # Shift points to cluster them in a region where distances are ~2R
    # For R ~ 7000-10000, we want many pairs with dist <= 2R
    # We'll create points in a disk of radius ~R, so many pairs are within 2R
    
    # Generate points in a disk of radius ~8000
    cx, cy = 0, 0
    R_target = 8000
    points = []
    for i in range(n):
        # Polar coordinates with random angle and radius
        angle = rng.rand(0, 359999) / 100000.0  # ~0 to 3.6 rad
        radius = rng.rand(0, int(R_target * 0.95))  # up to ~7600
        x = int(cx + radius * math.cos(angle))
        y = int(cy + radius * math.sin(angle))
        points.append((x, y))
    
    # Format output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure size limit (13007 bytes from telemetry)
    assert len(data.encode()) <= 13007, f"Data size {len(data.encode())} exceeds limit"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```