```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: generate 3 points where two are at distance exactly 2R, and R is optimal
    # For R=1, distance=2. Use integer coordinates: (0,0), (2,0), and a third point not collinear
    # To avoid floating point issues, use integer coordinates only.
    # Construction from hypothesis: points (0,0), (2,0), (1,1) — but check distances:
    # d(0,0)-(2,0)=2, d(0,0)-(1,1)=sqrt(2)≈1.414, d(2,0)-(1,1)=sqrt(2)≈1.414
    # For R=1, need 2R=2, so only the first pair is at exactly 2R — should not be connected.
    # But the minimal R for 3 points in triangle is determined by the largest minimal distance.
    # Actually, for equilateral triangle of side s, optimal R = s/2 (since any two must be ≥2R apart if same color).
    # But with 2 colors, we can split into two groups. For 3 points, one color has at least 2 points.
    # So R ≤ max_{i<j} d(i,j) / 2. To maximize R, we want the minimal possible max pairwise distance.
    # For 3 points, minimal max pairwise distance is achieved by equilateral triangle.
    # But hypothesis uses collinear points: (0,0), (2,0), (1,0) — but points must be distinct, and (1,0) is distinct.
    # However, (0,0), (2,0), (1,0) are collinear and distinct. Distances: 2,1,1. So max pairwise=2, so R≤1.
    # At R=1, (0,0) and (2,0) are at distance 2=2R — should not be connected (no interference).
    # So they can be same color. The third point (1,0) is at distance 1 from both, so if same color as either, need 1>=2R=2? No.
    # So (1,0) must be opposite color to both (0,0) and (2,0), but then (0,0) and (2,0) can be same color.
    # So R=1 is feasible.
    
    # To avoid floating point in validator, use integer coordinates only.
    # Use points: (0,0), (2,0), (1,0) — but validator requires integer coordinates, and these are integers.
    # However, the example in hypothesis used (1,1e-07) which is non-integer — we must avoid that.
    
    # Let's generate 3 points: (0,0), (2,0), (1,0)
    n = 3
    points = [(0, 0), (2, 0), (1, 0)]
    
    # Format output
    lines = [str(n)]
    for x, y in points:
        lines.append(f"{x} {y}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```