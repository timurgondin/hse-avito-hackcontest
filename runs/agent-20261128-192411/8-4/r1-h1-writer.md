```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case: chain graph (path) with N=10^5 vertices, M=N-1 edges
    # S=1, T=N ensures BFS visits all vertices in order, and naive BFS scanning all edges per vertex causes O(N*M)
    N = 100000
    M = N - 1
    S = 1
    T = N
    
    # Build chain: edges (1,2), (2,3), ..., (N-1, N)
    edges = []
    for i in range(1, N):
        edges.append((i, i+1))
    
    # Construct input data
    data = f"{N} {M}\n"
    for a, b in edges:
        data += f"{a} {b}\n"
    data += f"{S} {T}\n"
    
    # Verify size (optional but safe)
    assert len(data.encode()) <= 2 * 1024 * 1024  # well under 256 MiB
    print(data, end='')

if __name__ == '__main__':
    main()
```