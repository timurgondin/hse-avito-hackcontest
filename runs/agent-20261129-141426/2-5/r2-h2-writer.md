```python
import sys
import random
import math

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for hypothesis 2: 4 points at square corners + center
    # Optimal R = sqrt(2)/2 where center-to-corner distance = sqrt(2) = 2R
    # At R = sqrt(2)/2, edges from center to corners are NOT added (strict <)
    # But for any R' > R, these edges appear and may create odd cycle
    
    # Generate variant with 5 points: square corners + center
    # Adjust coordinates to be integers: scale by 2 to avoid floats
    # Square: (0,0), (0,2), (2,0), (2,2), center: (1,1)
    # Distances: side=2, diagonal=2*sqrt(2)≈2.828, center-corner=sqrt(2)≈1.414
    
    # For R = sqrt(2)/2 ≈ 0.7071: 2R = sqrt(2) ≈ 1.4142
    # center-corner distance = sqrt(2) = 2R → no edge (strict inequality)
    # side distance = 2 > 2R → no edge (2/2=1 > 0.7071)
    # diagonal distance = 2*sqrt(2) > 2R → no edge (sqrt(2) > 0.7071)
    # Graph is empty → bipartite
    
    # For R' = 0.7072 > R: 2R' ≈ 1.4144 > sqrt(2)
    # center-corner: sqrt(2) < 2R' → edge added
    # side: 2 > 2R' → no edge
    # diagonal: 2*sqrt(2) ≈ 2.828 > 2R' → no edge
    # Graph: 4 edges from center to corners → star graph → bipartite
    
    # For R'' = 1.0: 2R'' = 2
    # side: 2 == 2 → no edge (strict <)
    # center-corner: sqrt(2) < 2 → edge
    # diagonal: 2.828 > 2 → no edge
    # Still bipartite
    
    # For R''' = 1.0001: 2R = 2.0002
    # side: 2 < 2.0002 → edge added
    # Now we have square with all sides and center connected to corners
    # Check for odd cycle: corner0-center-corner1-side0-corner0? 
    # corner0(0,0)-center(1,1): edge, center-corner1(0,2): edge, corner1-corner0: edge (side)
    # forms triangle → odd cycle → non-bipartite
    
    # So optimal R is just below 1.0, where sides appear and create odd cycles
    
    # To make it more robust, use exact construction:
    # Points: (0,0), (0,2), (2,0), (2,2), (1,1)
    # At R=1: 2R=2, so sides (dist=2) are NOT edges (strict <), center-corner edges exist (dist=sqrt(2)<2)
    # At R=1+ε: sides become edges, creating 4-cycle with center? 
    # Actually: corner0-center-corner1-side0-corner0 is triangle only if corner0-corner1 is edge
    # corner0(0,0)-corner1(0,2): dist=2, so at R=1+ε, dist=2 < 2(1+ε) → edge exists → triangle exists
    
    # Therefore optimal R = 1.0 (since at R=1, no triangle because sides not edges yet)
    
    # Generate with integer coordinates
    points = [(0, 0), (0, 2), (2, 0), (2, 2), (1, 1)]
    
    n = 5
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```