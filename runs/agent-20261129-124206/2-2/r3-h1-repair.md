```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Construction from hypothesis: equilateral triangle with side exactly 2R*
    # Choose R* = 1.0, so side = 2.0
    # Points: (0,0), (2,0), (1, sqrt(3))
    # This gives 3 points, but problem requires N >= 3, and example uses N=4
    # For minimal valid counterexample, use N=3 (minimum allowed)
    n = 3
    points = [(0, 0), (2, 0), (1, math.sqrt(3))]
    
    # Format output exactly as required
    out_lines = []
    out_lines.append(str(n))
    for x, y in points:
        out_lines.append(f"{x} {y}")
    
    data = "\n".join(out_lines) + "\n"
    # Ensure size constraint (no explicit limit given, but validator expects integer coords)
    assert len(data.encode()) <= 1024, "Output too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```