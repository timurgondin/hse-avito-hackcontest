```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    rng = RNG(seed)
    
    # Generate test case according to construction in hypothesis:
    # Two non-overlapping layers, both covering full base, first with 3 blocks, second with 2 blocks.
    # First layer: [0, 10), second: [5, 15). Blocks of second layer start later but end earlier.
    # First layer: 3 blocks, second: 2 blocks.
    # Base: W=10, L=10.
    
    W, L = 10, 10
    # Layer 1: z in [0, 10), 3 blocks
    # Block 1: (0,0,0)-(5,10,10)
    # Block 2: (5,0,0)-(7,5,10)
    # Block 3: (5,5,0)-(10,10,10)
    # Layer 2: z in [5, 15), 2 blocks
    # Block 4: (0,0,5)-(10,5,15)
    # Block 5: (0,5,5)-(10,10,15)
    
    # Total blocks: 5
    N = 5
    
    blocks = [
        (0, 0, 0, 5, 10, 10),   # block 1
        (5, 0, 0, 7, 5, 10),    # block 2
        (5, 5, 0, 10, 10, 10),  # block 3
        (0, 0, 5, 10, 5, 15),   # block 4 (note: y2=5, so y in [0,5))
        (0, 5, 5, 10, 10, 15)   # block 5
    ]
    
    # Adjust block 4 and 5 to have correct y2 > y1
    # Block 4: (0,0,5)-(10,5,15)
    # Block 5: (0,5,5)-(10,10,15)
    
    # Output
    out = []
    out.append(f"{N} {W} {L}")
    for b in blocks:
        out.append(f"{b[0]} {b[1]} {b[2]} {b[3]} {b[4]} {b[5]}")
    
    data = "\n".join(out)
    print(data)

if __name__ == "__main__":
    main()
```