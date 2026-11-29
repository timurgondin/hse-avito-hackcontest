```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 points as per trigger: (0,0), (2,0), (1, eps)
    # With eps = 1e-9, distance between (0,0) and (2,0) = 2.0 = 2R (R=1)
    # But due to floating point, dist might be slightly <2 or >2 depending on eps
    # We use integer coordinates scaled to avoid floating point issues in input,
    # but construct a case where d = 2R is representable exactly in double
    
    # Use points: (0,0), (2,0), (1, 1) -> but this gives d=2 for first pair, but triangle is equilateral? No.
    # Let's use: (0,0), (2,0), (1, 1e-9) -> but need integer coords.
    # Instead: scale by 1e9: (0,0), (2*1e9,0), (1e9,1) -> but coords must be <=1e4 in abs.
    
    # So use small integer coords that approximate the construction:
    # (0,0), (2,0), (1,1) -> d(0,0)-(2,0)=2, d(0,0)-(1,1)=sqrt(2)≈1.414, d(2,0)-(1,1)=sqrt(2)
    # For R=1: need all same-color pairs >=2. But (0,0)-(2,0)=2, so if same color, ok (>=2-eps).
    # But if we force them to be different colors, then R can be larger? No, R=1 is max possible?
    # Actually: with 3 points, bipartition must assign two to one color, one to other.
    # The two same-color must be at least 2R apart. Max R = min over partitions of max dist between same-color pair /2.
    # Partitions: {0,1} & {2}: dist(0,1)=2 -> R<=1; {0,2}&{1}: dist(0,2)=sqrt(2) -> R<=sqrt(2)/2≈0.707; {1,2}&{0}: same.
    # So optimal R=1, with partition (0,1) same color, (2) other.
    # But if solution uses <=2*mid instead of <2*mid, then for mid=1, it adds edge (0,1) because dist=2 <=2*1.
    # Then graph has edge (0,1), and edges (0,2), (1,2) (since sqrt(2)<2), so triangle -> odd cycle -> R<1.
    # So this is a valid construction.
    
    # But problem says coords must be integers and <=1e4 in abs. Our coords (0,0), (2,0), (1,1) are valid.
    n = 3
    points = [(0, 0), (2, 0), (1, 1)]
    
    # Output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```