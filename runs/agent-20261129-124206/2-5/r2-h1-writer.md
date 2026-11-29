```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    coords = []
    # Generate n points on a circle of radius R to maximize number of distinct distances
    # Use irrational angle step to ensure all pairwise distances are distinct (or nearly so)
    # Circle radius chosen so that distances span a wide range
    R = 5000.0
    # Use golden ratio for irrational angle step
    phi = (1 + math.sqrt(5)) / 2
    angle_step = 2 * math.pi / (phi * n)
    
    for i in range(n):
        angle = i * angle_step
        x = int(R * math.cos(angle))
        y = int(R * math.sin(angle))
        coords.append((x, y))
    
    # Build test data
    data = [str(n)]
    for x, y in coords:
        data.append(f"{x} {y}")
    
    result = "\n".join(data) + "\n"
    # Ensure output fits in memory limits (256 MiB is huge, this is tiny)
    assert len(result.encode()) <= 10 * 1024 * 1024, "Output too large"
    print(result, end='')

if __name__ == "__main__":
    main()
```