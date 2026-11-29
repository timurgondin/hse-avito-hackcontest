```python
import sys
import random
import math

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two clusters far apart, each forming a dense graph for R ~ 0.8
    # First cluster: 3 points in [0,1]x[0,1]
    # Second cluster: 3 points in [100,101]x[100,101]
    # For R=0.8, max distance within cluster < 2R=1.6, so edges exist within clusters
    # Distance between clusters > 100 > 1.6, so no edges between clusters
    
    # Generate 6 points: 3 in first cluster, 3 in second
    points = []
    # First cluster: random points in [0,1]x[0,1]
    for _ in range(3):
        x = random.uniform(0.0, 1.0)
        y = random.uniform(0.0, 1.0)
        points.append((x, y))
    
    # Second cluster: random points in [100,101]x[100,101]
    for _ in range(3):
        x = random.uniform(100.0, 101.0)
        y = random.uniform(100.0, 101.0)
        points.append((x, y))
    
    # Set R such that within each cluster, all pairs are within 2R (so edges exist)
    # and between clusters, all pairs are > 2R (no edges)
    # Max distance within cluster: sqrt(2) ≈ 1.414, so 2R > 1.414 => R > 0.707
    # Min distance between clusters: 99 (if points at corners), so 2R < 99 => R < 49.5
    # Choose R = 0.8, so 2R = 1.6
    R = 0.8
    
    # Output
    n = len(points)
    print(n)
    for x, y in points:
        print(f"{x:.6f} {y:.6f}")

if __name__ == "__main__":
    main()
```