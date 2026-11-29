```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for precision WA: 3 points where two are exactly 2R apart
    # and third is very close to the midpoint, making the graph non-bipartite
    # when incorrectly including edge for distance == 2R
    
    # Generate R = 1, so 2R = 2
    # Points: (0,0), (2,0), (1, eps) where eps is very small
    
    # Make coordinates integers by scaling: multiply all by 10^9 to keep eps as integer
    # But problem says coordinates are integers, so we need integer coordinates
    # Use: (0, 0), (2000000000, 0), (1000000000, 1)
    # Distance between first two = 2000000000, so R = 1000000000
    # Distance from midpoint to third point = 1
    
    # To make it more robust and fit within coordinate limits (|x|,|y| <= 10^4)
    # Scale down: use (0,0), (20000, 0), (10000, 1)
    # Distance between first two = 20000, so R = 10000
    # Distance from midpoint to third = 1
    
    # But we need to ensure that with R=10000, the two far points are NOT connected
    # (since distance = 20000 = 2*R, should be excluded)
    # And the third point is within R of both far points: sqrt(10000^2 + 1^2) ≈ 10000.00005 > 10000
    # So actually third point is NOT within R of far points when R=10000
    
    # Let's adjust: need third point close enough to both far points
    # For points A(0,0), B(d,0), C(x,y), need AC <= R and BC <= R, with d = 2R
    # The intersection of two circles radius R centered at A and B is only the midpoint (R,0)
    # So we need C very close to (R,0), i.e., (R, eps)
    # Then AC = sqrt(R^2 + eps^2) ≈ R + eps^2/(2R) > R, so C is outside both circles
    
    # To have C inside both circles, need eps^2 < R^2 - (d/2)^2 = R^2 - R^2 = 0, impossible
    # So for d=2R, the circles touch at one point only
    
    # Therefore, for R=10000, points (0,0), (20000,0), (10000,1):
    # distance(0,0)-(20000,0) = 20000 = 2R -> should NOT be connected
    # distance(0,0)-(10000,1) = sqrt(10000^2 + 1) ≈ 10000.00005 > R -> no edge
    # distance(20000,0)-(10000,1) = sqrt(10000^2 + 1) ≈ 10000.00005 > R -> no edge
    
    # This gives an empty graph, which is bipartite, so R can be larger
    
    # Correct construction: need points where the graph becomes non-bipartite only when
    # we incorrectly include the edge for distance == 2R
    
    # Use 4 points: A(0,0), B(2,0), C(1,1), D(1,0)
    # With correct logic (strict < 2R):
    # At R=1: AB distance=2 -> no edge (2R=2, strict < fails)
    # AC=sqrt(2)≈1.414<2 -> edge, BC=sqrt(2)<2 -> edge, AD=1<2 -> edge, BD=1<2 -> edge, CD=sqrt(1)=1<2 -> edge
    # Graph: A-C-B-A triangle? A-C, C-B, B-D, D-A, C-D -> has triangle C-D-A-C? A-C, C-D, D-A: yes!
    # So even with correct logic, there's an odd cycle at R=1
    
    # Let's try: A(0,0), B(2,0), C(1,0.0000001)
    # At R=1: AB=2 -> no edge (correct), AC≈sqrt(1+1e-14)≈1.000000000000005>1 -> no edge, same for BC
    # Empty graph again
    
    # Key insight: need a case where the optimal R is exactly d/2 for some pair, and the graph
    # with <= would include that edge, creating an odd cycle, while with < it doesn't
    
    # Classic example: equilateral triangle with side 2, R=1
    # Points: A(0,0), B(2,0), C(1,sqrt(3))
    # All distances = 2, so at R=1, no edges with strict <, graph is empty -> bipartite
    # With <=, all edges present -> triangle (odd cycle) -> not bipartite
    
    # But sqrt(3) is not integer! Need integer coordinates.
    
    # Use Pythagorean triple: 3-4-5 triangle scaled
    # Points: A(0,0), B(6,0), C(3,4)
    # AB=6, AC=5, BC=5
    # At R=3: 2R=6
    # AB=6 -> with <= included, with < excluded
    # AC=5<6 -> edge, BC=5<6 -> edge
    # Graph with <=: triangle A-B-C-A (odd cycle) -> not bipartite
    # Graph with <: only edges A-C, B-C -> bipartite (color A=1, B=1, C=2)
    
    # So optimal R=3 for correct solution, but wrong solution would find R<3
    
    # Verify: with R=3, correct graph has edges AC, BC only -> bipartite
    # With R slightly less than 3, say 2.999999, 2R=5.999998
    # AB=6>5.999998 -> no edge, AC=5<5.999998 -> edge, BC=5<5.999998 -> edge
    # Still bipartite, so optimal R=3
    
    # Generate with seed variation: scale and translate
    
    n = 3
    # Base triangle: (0,0), (6,0), (3,4)
    base = [(0, 0), (6, 0), (3, 4)]
    
    # Apply random scale and translation
    scale = random.randint(1, 1000)
    tx = random.randint(-5000, 5000)
    ty = random.randint(-5000, 5000)
    
    points = []
    for x, y in base:
        nx = x * scale + tx
        ny = y * scale + ty
        # Ensure coordinates within [-10^4, 10^4]
        # Scale max: 6*1000=6000, plus translation ±5000 -> max 11000, too big
        # Limit scale to ensure |nx|,|ny| <= 10000
        if abs(nx) > 10000 or abs(ny) > 10000:
            # Rescale
            scale = min(1000, 10000 // max(6,4))
            nx = x * scale + tx
            ny = y * scale + ty
        points.append((nx, ny))
    
    # Output
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```