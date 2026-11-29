```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two groups
    # Group 1: 3 collinear points with distances 1, 1, 2 (no edges when 2R=2.0)
    # Group 2: equilateral triangle with side 1.5 (all edges present when 2R=2.0)
    
    # Group 1: points at (0,0), (1,0), (2,0)
    p1 = (0.0, 0.0)
    p2 = (1.0, 0.0)
    p3 = (2.0, 0.0)
    
    # Group 2: equilateral triangle with side 1.5, shifted to avoid overlap
    # Using height = 1.5 * sqrt(3)/2 ≈ 1.299
    h = 1.5 * (3**0.5) / 2
    # Shift group 2 far enough from group 1 (x >= 10)
    x_offset = 10.0
    p4 = (x_offset, 0.0)
    p5 = (x_offset + 1.5, 0.0)
    p6 = (x_offset + 0.75, h)
    
    points = [p1, p2, p3, p4, p5, p6]
    
    # R = 1.0, so 2R = 2.0
    # Group 1: distances are 1, 2, 1 -> only distance 2 >= 2R, so edges for distances < 2.0: (0,1), (1,2) -> path of length 2 (bipartite)
    # Group 2: all distances = 1.5 < 2.0 -> triangle (odd cycle) -> not bipartite
    
    R = 1.0
    # Output
    n = 6
    print(n)
    for x, y in points:
        print(f"{x:.6f} {y:.6f}")
    print(f"{R:.6f}")
    # Expected answer: impossible, but buggy solution may output R=1.0 and some coloring
    # We output a valid coloring for the first group and arbitrary for second (buggy solution will fail)
    # But per problem, we must output a test, not the answer
    # Actually, the generator should output just the input, not the expected output
    # So we stop after printing the points

if __name__ == "__main__":
    main()
```