```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Construction: equilateral triangle with side exactly 2R*, where R* is optimal
    # Points: (0,0), (2,0), (1, sqrt(3)) -> side length = 2
    # So optimal R* = 1.0, and distance between any pair = 2 = 2*R*
    # Valid coloring exists: [1,2,1] or [2,1,2]
    n = 3
    points = [(0, 0), (2, 0), (1, math.sqrt(3))]
    
    # Format output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure size constraint (no explicit limit given, but keep minimal)
    assert len(data.encode()) <= 1024, "Output too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```