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
    
    # Generate a valid test case that triggers the described bug:
    # Two overlapping height intervals: first needs 3 blocks to cover base, second needs 2.
    # Second interval starts later but finishes earlier, so scanning by z first hits 3-block cover.
    
    W, L = 10, 10
    N = 5
    
    # Block 1: covers [0,5]x[0,10] at z in [0,5]
    # Block 2: covers [5,10]x[0,5] at z in [0,5]
    # Block 3: covers [5,10]x[5,10] at z in [0,5]
    # Together blocks 1-3 cover full 10x10 base in z-range [0,5] -> needs 3 blocks
    
    # Block 4: covers [0,10]x[0,5] at z in [3,7]
    # Block 5: covers [0,10]x[5,10] at z in [3,7]
    # Together blocks 4-5 cover full 10x10 base in z-range [3,5] (overlap with first set) -> needs only 2 blocks
    
    blocks = [
        (0, 0, 0, 5, 10, 5),   # block 1
        (5, 0, 0, 10, 5, 5),   # block 2
        (5, 5, 0, 10, 10, 5),  # block 3
        (0, 0, 3, 10, 5, 7),   # block 4
        (0, 5, 3, 10, 10, 7),  # block 5
    ]
    
    # Output
    lines = []
    lines.append(f"{N} {W} {L}")
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    data = "\n".join(lines)
    assert len(data.encode()) <= 1024
    print(data)

if __name__ == "__main__":
    main()
```