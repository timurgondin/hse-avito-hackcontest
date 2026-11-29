```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 points on a line: (0,0), (0,d), (0,2d)
    # d must be small enough so coordinates <= 10^4 in absolute value
    # Use d = 2 + 1e-14, but since coordinates must be integers, scale and round
    # Actually, to satisfy integer coordinates and avoid >10^4, use small d
    # Let's use d = 2, but make it work for the mechanism: need d such that
    # after binary search, lb may be slightly less than optimal R = d/2
    
    # For integer coordinates, use points: (0,0), (0,2), (0,4) -> d=2, optimal R=1
    # But mechanism requires floating point issues, so use larger d to allow
    # representation issues in binary search
    
    # Use d = 20000, points: (0,0), (0,20000), (0,40000) -> violates coordinate limit
    # So use d = 2000, points: (0,0), (0,2000), (0,4000)
    
    # To trigger mechanism, need case where binary search ends with lb slightly less than optimal
    # For 3 collinear points A, B, C with AB = BC = d, optimal R = d/2
    # Graph at R = d/2: edges between A-B and B-C (since distance = d = 2R)
    # At R < d/2: no edges, so bipartite (any coloring works)
    # At R = d/2: path A-B-C, still bipartite
    # At R > d/2: edge A-C appears (distance 2d > 2R? no, 2d > 2R when R < d, so for R in (d/2, d) we have edges A-B, B-C, A-C -> triangle, not bipartite)
    # So optimal R = d/2
    
    # With d=2000, points: (0,0), (0,2000), (0,4000) -> max coordinate 4000 <= 10^4
    n = 3
    points = [(0, 0), (0, 2000), (0, 4000)]
    
    # Format output
    out_lines = [str(n)]
    for x, y in points:
        out_lines.append(f"{x} {y}")
    
    print("\n".join(out_lines))

if __name__ == "__main__":
    main()
```