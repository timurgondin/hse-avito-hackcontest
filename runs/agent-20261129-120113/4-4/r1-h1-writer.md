```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: large W, L, N with overlapping XY-projections
    # Each block covers almost entire XY-plane (to maximize area per block), but non-overlapping in 3D (different Z)
    # This forces naive 2D coverage update to do O(W*L) per block → O(N*W*L) total
    
    W = 10000
    L = 10000
    N = 100000
    
    # Generate blocks: all have same XY-projection [0, W) × [0, L), but disjoint in Z
    # Z-coordinates: z1_i = i * 2, z2_i = i * 2 + 1 for i in 0..N-1
    # This ensures no volume overlap but full XY overlap
    
    data = f"{N} {W} {L}\n"
    for i in range(N):
        x1, y1, z1 = 0, 0, i * 2
        x2, y2, z2 = W, L, i * 2 + 1
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Verify size constraint (256 MiB = 256 * 1024 * 1024 bytes)
    assert len(data.encode()) <= 256 * 1024 * 1024, "Output too large"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```