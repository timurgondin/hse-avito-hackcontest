```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Generate points in a small square to make graph dense for large R
    # All points within 1x1 square, so max distance < sqrt(2) ≈ 1.414
    # For R >= 0.707, all pairs will be within 2R, making graph complete
    # We'll use R = 0.7071067811865476 (sqrt(2)/2) as the threshold
    
    # Use deterministic pseudo-random generation based on seed
    x_coords = []
    y_coords = []
    a, b = 1103515245, 12345
    m = 2**31
    state = seed
    for _ in range(n):
        state = (a * state + b) % m
        x = state / m * 0.999 + 0.0005  # [0.0005, 0.9995]
        state = (a * state + b) % m
        y = state / m * 0.999 + 0.0005  # [0.0005, 0.9995]
        x_coords.append(x)
        y_coords.append(y)
    
    # The optimal R is sqrt(2)/2 ≈ 0.7071067811865476
    # At this R, all pairs have distance <= sqrt(2) = 2R, so graph is complete
    # For bipartite check: complete graph with n>=3 is not bipartite
    # So we need slightly less than sqrt(2)/2 to make graph bipartite
    
    # Actually, for any R < sqrt(2)/2, there exist pairs with distance > 2R
    # But in our case all distances are <= sqrt(2), so for R < sqrt(2)/2, 
    # some edges will be missing, potentially making graph bipartite
    
    # Let's compute the maximum distance in our set
    max_dist = 0.0
    for i in range(n):
        for j in range(i+1, n):
            dx = x_coords[i] - x_coords[j]
            dy = y_coords[i] - y_coords[j]
            dist = math.sqrt(dx*dx + dy*dy)
            if dist > max_dist:
                max_dist = dist
    
    # The threshold R is max_dist / 2
    R = max_dist / 2.0
    
    # For output, we need a valid 2-coloring
    # Build graph for R (with tolerance) and find bipartition
    # Using BFS for bipartition
    adj = [[] for _ in range(n)]
    eps = 1e-9
    for i in range(n):
        for j in range(i+1, n):
            dx = x_coords[i] - x_coords[j]
            dy = y_coords[i] - y_coords[j]
            dist = math.sqrt(dx*dx + dy*dy)
            # Edge exists if dist < 2*R + eps (but we use R from data, so dist <= 2*R)
            # For bipartite, we need dist >= 2*R - 2e-6 for same color
            # So we connect if dist < 2*R - 1e-6 (strictly less than threshold)
            if dist < 2*R - 1e-6:
                adj[i].append(j)
                adj[j].append(i)
    
    # BFS for bipartition
    color = [-1] * n
    for i in range(n):
        if color[i] == -1:
            color[i] = 0
            queue = [i]
            while queue:
                u = queue.pop(0)
                for v in adj[u]:
                    if color[v] == -1:
                        color[v] = 1 - color[u]
                        queue.append(v)
                    elif color[v] == color[u]:
                        # Should not happen for valid input
                        color[v] = 1 - color[u]
    
    # Output
    print("{:.15f}".format(R))
    print(" ".join(str(c+1) for c in color))

if __name__ == "__main__":
    main()
```