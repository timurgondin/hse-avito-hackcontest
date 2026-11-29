```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: large W, L, and many blocks
    # covering the entire W x L area, maximizing total covered area
    # Construction: N blocks, each covering the full W x L in XY, but at different Z levels
    # This forces naive solutions to do O(W*L) work per block (e.g., updating 2D coverage array)
    
    # Use seed to generate parameters deterministically
    # Maximize: N * (W * L) while staying within constraints
    # Constraints: N <= 10^5, W, L <= 10^4, so W*L <= 10^8
    # To maximize total operations: use W=10000, L=10000, N=100000
    # But total area would be 10^5 * 10^8 = 10^13 operations — too big for file size too
    
    # Instead, use moderate W, L but many blocks with large area
    # For file size: each block needs ~30 bytes, so N=10^5 needs ~3MB — acceptable
    # But naive solution would do 10^5 * 10^8 = 10^13 ops — TLE
    
    # Use W=10000, L=10000, N=100000
    # Each block: (0, 0, z_i, 10000, 10000, z_i+1) for increasing z_i
    # This gives maximum possible area per block (10^8) and maximum N (10^5)
    
    W, L = 10000, 10000
    N = 100000
    
    # Generate z-coordinates deterministically from seed
    # Use linear congruential generator for determinism
    a, c, m = 1103515245, 12345, 2**31
    z = seed
    z_coords = []
    for i in range(N):
        z = (a * z + c) % m
        z_coords.append(z)
    
    # Sort to ensure z1 < z2 for each block and avoid overlap
    z_coords.sort()
    
    # Build output
    lines = [f"{N} {W} {L}"]
    for i in range(N):
        z1 = z_coords[i]
        z2 = z1 + 1  # minimal height
        # Block covers full W x L in XY
        line = f"0 0 {z1} {W} {L} {z2}"
        lines.append(line)
    
    data = "\n".join(lines) + "\n"
    
    # Verify file size (should be under 256 MiB = 268435456 bytes)
    assert len(data.encode()) <= 268435456, "Output too large"
    
    print(data, end='')

if __name__ == '__main__':
    main()
```