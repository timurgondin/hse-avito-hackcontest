import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    random.seed(int(sys.argv[1]))
    
    # Decide test type: 0=small random, 1=collinear, 2=grid, 3=degenerate (impossible to color with R>0)
    typ = random.choice([0, 0, 0, 1, 2, 3])
    
    if typ == 0:
        # Small random: N in [3, 8], coords in [-5,5]
        n = random.randint(3, 8)
        pts = set()
        while len(pts) < n:
            x = random.randint(-5, 5)
            y = random.randint(-5, 5)
            pts.add((x, y))
        points = list(pts)
    elif typ == 1:
        # Collinear: 3 points on line, e.g., (0,0), (0,1), (0,2)
        n = random.randint(3, 5)
        points = [(0, i) for i in range(n)]
    elif typ == 2:
        # Grid: e.g., 2x2 square (like example 1)
        n = random.choice([4, 9])
        if n == 4:
            points = [(0,0), (0,1), (1,0), (1,1)]
        else:
            points = [(i, j) for i in range(3) for j in range(3)]
    elif typ == 3:
        # Degenerate: 3 collinear points with equal spacing — but this is still solvable!
        # Actually, all inputs are solvable (R=0 always works), so no impossible case.
        # Let's make a case where R must be 0? No — R=0 always works.
        # So skip impossible.
        # Instead: make a case where optimal R is 0? Not possible unless all points same — but points distinct.
        # So skip.
        # Use small random again.
        n = random.randint(3, 6)
        points = [(random.randint(-2,2), random.randint(-2,2)) for _ in range(n)]
        points = list(set(points))
        while len(points) < n:
            points.append((random.randint(-2,2), random.randint(-2,2)))
            points = list(set(points))
    else:
        n = 3
        points = [(0,0), (0,1), (0,2)]
    
    # Ensure distinctness and n>=3
    points = list(set(points))
    while len(points) < 3:
        points.append((random.randint(-10,10), random.randint(-10,10)))
        points = list(set(points))
    points = points[:1200]
    n = len(points)
    
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
