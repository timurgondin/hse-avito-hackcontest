```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: 3 points on a line with distances 1 and 1
    # Optimal R = 1.0, where distance between first and third is exactly 2R
    # Using <= in wrong solution includes edge (0,0)-(0,2) making graph non-bipartite
    # But correct solution uses < 2R, so excludes this edge, graph remains bipartite
    
    # Randomize slightly to avoid hardcoding, but preserve structure
    base_y = random.randint(-1000, 1000)
    points = [
        (0, base_y),
        (0, base_y + 1),
        (0, base_y + 2)
    ]
    
    n = 3
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure output fits in constraints (no byte limit specified, but this is tiny)
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```