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
    # Generate points on a circle to maximize minimal distance while keeping all distances distinct
    # Use slightly perturbed circle to ensure all pairwise distances are distinct
    for i in range(n):
        angle = (i * 2 * math.pi / n) + (next_int() % 1000) / 1000000.0
        r = 5000.0 + (next_int() % 1000) / 1000.0
        x = int(r * math.cos(angle))
        y = int(r * math.sin(angle))
        coords.append((x, y))
    
    # Build input data
    data = f"{n}\n"
    for x, y in coords:
        data += f"{x} {y}\n"
    
    # Ensure size constraint (10KB max)
    assert len(data.encode()) <= 10240, f"Data size {len(data.encode())} exceeds limit"
    print(data, end='')

if __name__ == "__main__":
    main()
```