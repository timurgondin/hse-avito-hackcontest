```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 collinear points with distances exactly 2R between neighbors
    # For R=1, points at (0,0), (0,2), (0,4) give distances 2, 2, 4
    # This triggers the bug where dist == 2R is not considered as conflicting
    
    # Use seed to vary the base point and orientation slightly while keeping exact distances
    base_x = random.randint(-5, 5)
    base_y = random.randint(-5, 5)
    
    # Generate 3 points on a line with exact distances 2 between neighbors
    # Orientation: horizontal, vertical, or diagonal with integer coords
    orientation = random.randint(0, 2)
    
    if orientation == 0:  # vertical
        points = [(base_x, base_y), (base_x, base_y + 2), (base_x, base_y + 4)]
    elif orientation == 1:  # horizontal
        points = [(base_x, base_y), (base_x + 2, base_y), (base_x + 4, base_y)]
    else:  # diagonal (1,1) direction
        points = [(base_x, base_y), (base_x + 2, base_y + 2), (base_x + 4, base_y + 4)]
    
    # Add 1-5 extra points randomly to make N in [3, 1200] range but keep small
    n_extra = random.randint(0, 5)
    for _ in range(n_extra):
        x = random.randint(-10, 10)
        y = random.randint(-10, 10)
        # Ensure distinctness
        while (x, y) in points:
            x = random.randint(-10, 10)
            y = random.randint(-10, 10)
        points.append((x, y))
    
    n = len(points)
    assert 3 <= n <= 1200
    
    # Format output
    lines = [str(n)]
    for x, y in points:
        lines.append(f"{x} {y}")
    
    data = "\n".join(lines) + "\n"
    print(data, end="")

if __name__ == "__main__":
    main()
```