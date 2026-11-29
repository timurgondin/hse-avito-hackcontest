```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: create a polygon with a horizontal edge where point lies exactly on it
    # But due to floating point precision issues, x_intersect calculation may fail
    
    # Use large coordinates to amplify floating point errors
    # Edge: from (x1, y) to (x2, y) where x2 - x1 = 1 (minimal horizontal edge)
    # Point: (x1 + 0.5, y) lies exactly on the edge
    
    # To cause precision issues, use large base coordinates and small differences
    # Example: x1 = 10000, x2 = 10001, y = 10000
    # Point: (10000.5, 10000)
    
    # But we need integer coordinates, so we'll use rational representation
    # Let's use edge with slope 1/2 to create division that may cause precision issues
    
    # Create polygon: start with a rectangle, then add the problematic edge
    # Make N = 90000 (max) to satisfy constraints
    
    N = 90000
    # Base coordinates for the problematic edge
    base_x = 10000
    base_y = 10000
    
    # Problematic edge: from (base_x, base_y) to (base_x + 1, base_y + 2)
    # Point: (base_x + 1, base_y + 1) lies exactly on this edge (midpoint)
    # Check: parametric form: (base_x + t, base_y + 2t) for t in [0,1]
    # At t=0.5: (base_x + 0.5, base_y + 1) - but we need integer point
    
    # Actually, let's use horizontal edge for maximum precision issues
    # Edge: (base_x, base_y) to (base_x + 2, base_y)
    # Point: (base_x + 1, base_y) is exactly on the edge
    
    # For floating point issues: use large base and small differences
    # x_intersect calculation: x1 + (y0 - y1) * (x2 - x1) / (y2 - y1)
    # For horizontal edge: y2 == y1, so we avoid this case (division by zero)
    
    # Better: use nearly horizontal edge with large denominator
    # Edge: (0, 0) to (1, 2), point: (1, 1) lies on the line y = 2x? No, (1,1) not on it
    
    # Let's use edge from (0, 0) to (10000, 2), point (5000, 1)
    # Line equation: y = (2/10000)x = x/5000
    # At x=5000, y=1 exactly
    
    # But floating point: 5000 * 2 / 10000 = 10000/10000 = 1.0 exactly in float
    
    # To cause issues, use larger numbers where division isn't exact
    # Edge: (0, 0) to (9999, 2), point (4999, 1)
    # Check: 1 == 2 * 4999 / 9999 ? 2*4999=9998, 9998/9999 != 1
    
    # Let's use edge (0, 0) to (1, 10000), point (1, 10000) is vertex, not on edge interior
    
    # Correct construction: use edge where the intersection calculation has rounding error
    # Edge: (x1, y1) to (x2, y2), point (x0, y0) on the edge
    # x_intersect = x1 + (y0 - y1) * (x2 - x1) / (y2 - y1)
    
    # Use: x1=0, y1=0, x2=1, y2=3, point (1, 3) is vertex
    # Point (0,0) to (1,3), point (1,3) is endpoint
    
    # For interior point: edge (0,0) to (2,6), point (1,3)
    # x_intersect = 0 + (3-0)*(2-0)/(6-0) = 0 + 3*2/6 = 1.0 exactly
    
    # Need case where (y0-y1)*(x2-x1) is not divisible by (y2-y1)
    # Edge: (0,0) to (3,7), point (1, 7/3) not integer
    
    # Use: edge (0,0) to (10000, 3), point (3333, 1)
    # Check: 1 == 3*3333/10000 = 9999/10000 = 0.9999 != 1
    
    # Let's use edge (0,0) to (2,3), point (1, 1.5) not integer
    
    # Finally: use horizontal edge with large y-coordinate difference in other parts
    # But horizontal edge has y2==y1, so ray casting skips horizontal edges
    
    # Standard ray casting: skip horizontal edges, or handle specially
    
    # Better construction: use edge that's not horizontal but causes precision issue
    # Edge: (10000, 10000) to (10001, 10002), point (10001, 10001)
    # Check if point on edge: parametric t where x=10000+t, y=10000+2t
    # x=10001 => t=1, y=10000+2=10002 != 10001
    
    # Edge: (10000, 10000) to (10002, 10001), point (10001, 10000.5) not integer
    
    # Integer point on edge: need (x,y) such that (x-x1)*(y2-y1) == (y-y1)*(x2-x1)
    # Edge: (0,0) to (2,2), point (1,1) -