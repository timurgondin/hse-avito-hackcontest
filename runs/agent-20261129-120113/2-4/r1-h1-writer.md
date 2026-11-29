```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Generate n points in a small square to ensure graph is dense for all R >= 0.5
    # Coordinates in [0, 0.1] × [0, 0.1] so max distance < 0.15 < 2*0.5 = 1.0
    # This ensures for any R >= 0.5, all pairs are within distance 2R, so graph is complete
    # Use deterministic pseudo-random generation based on seed
    x = (seed * 1103515245 + 12345) % (10**9)
    y = (x * 1103515245 + 12345) % (10**9)
    
    points = []
    for i in range(n):
        x = (x * 1103515245 + 12345) % (10**9)
        y = (y * 1103515245 + 12345) % (10**9)
        # Scale to [0, 0.1] interval
        px = (x % 1000000) / 10000000.0
        py = (y % 1000000) / 10000000.0
        points.append((px, py))
    
    # Build output
    data = str(n) + "\n"
    for px, py in points:
        data += f"{px:.10f} {py:.10f}\n"
    
    # Ensure output size is reasonable (well under 256 MiB)
    assert len(data.encode()) <= 10 * 1024 * 1024, "Output too large"
    
    print(data.rstrip())

if __name__ == "__main__":
    main()
```