```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self, lo=0, hi=10**9):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return lo + (self.state % (hi - lo + 1))
    
    rng = RNG(seed)
    
    # Construction: N=10^5, W=10^4, L=10^4, all blocks have z1=0, z2=1
    # Each block is 1x10000 in xy-plane, shifted along y
    N = 100000
    W = 10000
    L = 10000
    
    # Generate blocks: block i covers [i%W, i%W+1] x [0, L] at z=[0,1]
    # To avoid overlap, ensure i%W+1 <= W, so i%W in [0, W-1]
    blocks = []
    for i in range(N):
        x1 = i % W
        x2 = x1 + 1
        y1 = 0
        y2 = L
        z1 = 0
        z2 = 1
        blocks.append((x1, y1, z1, x2, y2, z2, i+1))
    
    # Build output
    lines = [f"{N} {W} {L}"]
    for x1, y1, z1, x2, y2, z2, idx in blocks:
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    data = "\n".join(lines) + "\n"
    
    # Safety check: data size should be reasonable
    assert len(data.encode()) <= 2 * 1024 * 1024, "Output too large"
    
    print(data, end='')

if __name__ == '__main__':
    main()
```