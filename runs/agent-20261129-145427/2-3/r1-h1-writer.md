```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: equilateral triangle with side 2, perturbed slightly to trigger WA
    # For n=3, points: (0,0), (2,0), (1, sqrt(3)) -> all pairwise distances = 2
    # With R slightly > 1, graph becomes complete (dist < 2*R), but bipartite coloring is impossible for K3
    # However, the buggy DFS may incorrectly fail even earlier due to checking conflict after coloring
    
    n = 3
    # Generate exact equilateral triangle with side 2
    x1, y1 = 0, 0
    x2, y2 = 2, 0
    x3 = 1
    y3 = int(round(math.sqrt(3) * 1000)) / 1000.0  # sqrt(3) ≈ 1.7320508075688772
    
    # Use integer coordinates scaled by 1000 to avoid floating point issues in input
    coords = [(0, 0), (2000, 0), (1000, int(round(math.sqrt(3)*1000)))]
    
    # Perturb slightly to avoid exact distances = 2 (to test boundary behavior)
    # But keep within small integer coordinates as required
    coords = [(x + random.randint(-1, 1), y + random.randint(-1, 1)) for x, y in coords]
    
    # Ensure distinct points
    while len(set(coords)) < 3:
        coords = [(x + random.randint(-1, 1), y + random.randint(-1, 1)) for x, y in coords]
    
    # Format output
    lines = [str(n)]
    for x, y in coords:
        lines.append(f"{x} {y}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```