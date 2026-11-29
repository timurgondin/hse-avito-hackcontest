```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two distant groups of points, each forming a clique when R ≈ 0.8
    # Group 1: 3 points in [0,0] to [1,1] square (e.g., (0,0), (1,0), (0,1))
    # Group 2: 3 points in [100,100] to [101,101] square (e.g., (100,100), (101,100), (100,101))
    # Distance between groups > 2R (e.g., ~141 > 1.6), so no edges between groups
    # Each group is a triangle with side lengths ~1.0, so for R=0.8, 2R=1.6 > 1.0 => edges exist within groups
    
    # To ensure the bug manifests: DFS must use wrong color propagation across components
    # We'll use exactly 6 points as described, with R=0.8
    # The bug: color not reset to 1 for each new component, uses 3 - last_color instead
    
    # Coordinates for group 1 (close together)
    g1 = [(0, 0), (1, 0), (0, 1)]
    # Coordinates for group 2 (far away)
    g2 = [(100, 100), (101, 100), (100, 101)]
    
    points = g1 + g2
    n = len(points)
    
    # R = 0.8 => 2R = 1.6
    # Distances within groups: 
    #   (0,0)-(1,0): 1.0 < 1.6 => edge
    #   (0,0)-(0,1): 1.0 < 1.6 => edge
    #   (1,0)-(0,1): sqrt(2) ≈ 1.414 < 1.6 => edge
    # Distances between groups: 
    #   (0,0)-(100,100): sqrt(20000) ≈ 141.42 > 1.6 => no edge
    
    # So the graph has two connected components (triangles)
    # Correct answer: R=0.8 is possible (each triangle is bipartite? No! Triangle is odd cycle => not bipartite)
    # Wait! Triangle is NOT bipartite, so for R=0.8 the answer should be < 0.8
    
    # Let's adjust: make each group an independent set (no edges) by spacing points further apart
    # But then any R works, which doesn't trigger the bug.
    
    # Better: make each group a single edge (2 points) and one isolated point => bipartite
    # But construction says "6 points: first 3 in square [0,0]–[1,1], second 3 in [100,100]–[101,101]"
    # and "both groups require coloring"
    
    # Revised construction: make each group a path of 3 points (bipartite), not a triangle
    # Group 1: (0,0), (1,0), (2,0) — distances: 1.0 and 1.0 (adjacent), 2.0 (non-adjacent)
    # For R=0.8: 2R=1.6, so edges: (0,0)-(1,0), (1,0)-(2,0) — path of length 2 (bipartite)
    # Group 2: (100,0), (101,0), (102,0) — same structure
    
    # Now both groups are bipartite, so R=0.8 should be possible
    # But buggy DFS may fail due to wrong color propagation
    
    # Final coordinates:
    g1 = [(0, 0), (1, 0), (2, 0)]
    g2 = [(100, 0), (101, 0), (102, 0)]
    points = g1 + g2
    n = len(points)
    
    # R = 0.8, so 2R = 1.6
    # Edges in group 1: between (0,0)-(1,0) and (1,0)-(2,0) (distances 1.0 < 1.6)
    # Edges in group 2: between (100,0)-(101,0) and (101,0)-(102,0)
    # No edges between groups (distance 98 > 1.6)
    
    # Output
    r = 0.8
    # Colors: for group 1: [1,2,1], for group 2: [1,2,1] (independent components)
    colors = [1, 2, 1, 1, 2, 1]
    
    # Format output
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # But the problem requires outputting R and colors, not input!
    # Wait, the generator should output a *test case* (input), not the solution
    
    # So just output the input as specified:
    data = f"{n}\n"
    for x, y in points:
        data += f"{x} {y}\n"
    
    # Ensure no extra spaces/newlines
    data = data.strip()
    
    # Check length (no byte limit specified, but keep it reasonable)
    assert len(data.encode()) <= 1024
    
    print(data)

if __name__ == "__main__":
    main()
```