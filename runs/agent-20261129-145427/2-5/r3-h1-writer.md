```python
import sys
import random
import math

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 collinear points with distances exactly 2R between neighbors
    # Example: (0,0), (0,2), (0,4) -> optimal R=1, distances between neighbors = 2 = 2R
    # For variety, use different orientations and positions based on seed
    
    # Choose base point
    x0 = random.randint(-5, 5)
    y0 = random.randint(-5, 5)
    
    # Choose direction (horizontal, vertical, or diagonal)
    dirs = [(1, 0), (0, 1), (1, 1), (1, -1)]
    dx, dy = random.choice(dirs)
    
    # Normalize direction vector
    length = math.sqrt(dx*dx + dy*dy)
    dx, dy = dx/length, dy/length
    
    # Generate 3 points with distance 2 between neighbors (so R=1)
    points = []
    for i in range(3):
        px = x0 + int(round(dx * 2 * i))
        py = y0 + int(round(dy * 2 * i))
        points.append((px, py))
    
    # Occasionally add a 4th point to make it more interesting but still valid
    if random.random() < 0.5:
        # Add point not interfering with the 2R condition
        # Place it far enough from all existing points (> 2R = 2)
        while True:
            px = random.randint(-5, 5)
            py = random.randint(-5, 5)
            if all(math.sqrt((px - x)**2 + (py - y)**2) > 2.001 for x, y in points):
                points.append((px, py))
                break
    
    n = len(points)
    
    # Format output
    lines = [str(n)]
    for x, y in points:
        lines.append(f"{x} {y}")
    
    data = "\n".join(lines) + "\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```