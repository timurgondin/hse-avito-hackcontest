```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Construct worst-case: points on two parallel lines, spaced so that
    # optimal R is exactly half the minimal distance between points of same color
    # We'll place points in two interleaved sets (like checkerboard) on two lines y=0 and y=1
    # such that distance between adjacent points on same line is ~2R, but points from different lines are closer
    
    # Generate deterministic pseudo-random using seed
    class RNG:
        def __init__(self, seed):
            self.state = seed
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    
    rng = RNG(seed)
    
    # Build two sets: A and B (for two frequencies)
    # We'll create n points: first n//2 on line y=0, next n//2 on line y=1
    # But to force worst-case for the described algorithm, we need many distinct distances
    # So we'll spread points on two horizontal lines with varying x-coordinates
    
    points = []
    # Generate x-coordinates with high variance to maximize distinct distances
    for i in range(n):
        x = (rng.next() % 20000) - 10000  # in [-10000, 10000]
        y = 0.0 if i < n // 2 else 1.0
        points.append((x, y))
    
    # Sort by x to make structure clearer (doesn't affect worst-case nature)
    points.sort(key=lambda p: (p[1], p[0]))
    
    # Build input string
    data = f"{n}\n"
    for x, y in points:
        data += f"{int(x)} {int(y)}\n"
    
    # Ensure output fits in memory (well under 256 MiB)
    assert len(data.encode()) <= 10 * 1024 * 1024  # 10 MB limit is safe
    
    print(data, end='')

if __name__ == '__main__':
    main()
```