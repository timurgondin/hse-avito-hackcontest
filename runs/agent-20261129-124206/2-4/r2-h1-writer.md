```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Deterministic pseudo-random using seed
    state = seed
    def rand():
        nonlocal state
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        return state / 0x7FFFFFFF
    
    # Generate points in a circle of radius ~9000 to ensure many pairs are within 2R
    # We'll place points on two concentric circles to maximize edges in the graph for R near optimal
    points = []
    for i in range(n):
        angle = 2 * math.pi * i / n
        # Two interleaved circles: even i on outer, odd i on inner
        r = 9000.0 if i % 2 == 0 else 8500.0
        x = int(r * math.cos(angle))
        y = int(r * math.sin(angle))
        points.append((x, y))
    
    # Build data string
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure output fits in memory and time limits
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```