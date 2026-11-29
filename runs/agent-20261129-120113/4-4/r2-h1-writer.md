```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: W=L=10^4, N=10^5
    # All blocks have full XY-projection [0, W] x [0, L], non-overlapping in Z
    W, L = 10000, 10000
    N = 100000
    
    # Generate blocks with z1 = 2*i, z2 = 2*i+1 for i in [0, N-1]
    # This ensures no overlap in Z but full overlap in XY
    data_lines = []
    data_lines.append(f"{N} {W} {L}")
    
    for i in range(N):
        # All blocks span the entire W x L area
        x1, y1, z1 = 0, 0, 2 * i
        x2, y2, z2 = W, L, 2 * i + 1
        data_lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    data = "\n".join(data_lines) + "\n"
    
    # Verify size constraints (no explicit byte limit given, but keep reasonable)
    # This input is ~1.8MB, well within typical contest limits
    assert len(data.encode()) <= 2 * 10**6, "Output too large"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```