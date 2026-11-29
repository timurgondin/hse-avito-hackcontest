```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: many blocks with large XY coverage
    # but non-overlapping in 3D (different z-ranges), all sharing same XY projection
    W, L = 10000, 10000
    N = 100000
    
    # Generate N blocks: each covers almost entire XY (with tiny offsets to avoid overlap)
    # and has height 1, stacked vertically in z-direction
    blocks = []
    for i in range(N):
        # Slight offset to ensure non-overlapping: shift x1,y1 by i mod W, but keep coverage large
        # To guarantee non-overlap: use disjoint z-intervals [i, i+1]
        x1 = (i * 7) % (W - 100)  # deterministic pseudo-random shift
        y1 = (i * 13) % (L - 100)
        x2 = min(x1 + 100, W)
        y2 = min(y1 + 100, L)
        z1 = i
        z2 = i + 1
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Build output
    lines = [f"{N} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    data = "\n".join(lines) + "\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```