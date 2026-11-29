```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Deterministic worst-case: points on a circle to maximize edges near optimal R
    # Place points on circle of radius 1e4, equally spaced, so distances are maximized
    # but for R just below half the minimal distance between any two points of same color,
    # the graph becomes dense (all pairs within 2R)
    import math
    points = []
    for i in range(n):
        angle = 2 * math.pi * i / n
        x = int(10000 * math.cos(angle))
        y = int(10000 * math.sin(angle))
        points.append((x, y))
    
    # Output
    out = [str(n)]
    for x, y in points:
        out.append(f"{x} {y}")
    print("\n".join(out))

if __name__ == "__main__":
    main()
```