```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    def rng():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        return seed
    
    # Generate worst-case TLE: many blocks with same XY-projection and distinct z-intervals
    # forming a full cover of [0, H] with k blocks per layer, minimal k=1
    # All blocks: [0, W] x [0, L] x [z_i, z_{i+1}], where z_i = i * step
    # This creates N-1 intervals each covered by exactly 1 block, but z1+0.5 and z2-0.5 coincide
    # and skip the interior of intervals, causing WA in buggy solution
    
    N = 100000
    W = 10000
    L = 10000
    H = 10**9
    
    # Generate N blocks: first block [0,W]x[0,L]x[0, H//N], next [0,W]x[0,L]x[H//N, 2*H//N], etc.
    # Ensure z-coordinates are integers and non-overlapping
    step = H // N
    
    data = []
    data.append(f"{N} {W} {L}")
    
    for i in range(N):
        z1 = i * step
        z2 = (i + 1) * step
        # Ensure last block reaches H exactly
        if i == N - 1:
            z2 = H
        data.append(f"0 0 {z1} {W} {L} {z2}")
    
    result = "\n".join(data)
    assert len(result.encode()) <= 256 * 1024 * 1024  # within memory limit
    print(result)

if __name__ == "__main__":
    main()
```