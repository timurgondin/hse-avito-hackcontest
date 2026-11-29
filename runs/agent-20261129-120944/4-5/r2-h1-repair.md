```python
import sys
import bisect

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self, a, b):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return a + (self.state % (b - a + 1))
    
    rng = RNG(seed)
    
    # Construction from hypothesis: create blocks where z-intervals are disjoint
    # but at some z-level, projections have total area = W*L but don't cover rectangle
    # However, as per hypothesis correction, we use the mechanism: event ordering issue
    # Create two blocks with z2 of first == z1 of second, and start/end events order matters
    
    W, L = 2, 2
    N = 2
    blocks = []
    
    # Block 1: [0,2]x[0,1]x[0,1]
    blocks.append((0, 0, 0, 2, 1, 1))
    # Block 2: [0,1]x[0,2]x[1,2]
    blocks.append((0, 1, 1, 1, 2, 2))
    
    # This should be YES with 2 blocks, but if event ordering is wrong, might be NO
    # However, per problem, we need to output a valid test
    # For this construction, at z in [0,1): only block1 covers area 2
    # at z in [1,2): only block2 covers area 2
    # No level has total area 4, so answer is NO
    
    # But to match the hypothesis mechanism (event ordering issue), we need a case where
    # there IS a level with full coverage, but due to wrong event ordering it's missed
    
    # Let's create a valid YES case that exposes the bug:
    # Block1: [0,2]x[0,2]x[0,1]  -> covers full area in [0,1)
    # Block2: [0,2]x[0,2]x[1,2]  -> covers full area in [1,2)
    # At any level in (0,1) or (1,2), area=4, so should be YES with 1 block
    
    # But to trigger the event ordering bug, make z2 of block1 == z1 of block2
    # and ensure end event for block1 comes before start event for block2 in processing
    
    # Actually, let's make a case where the correct answer is YES with 1 block
    # but due to wrong event ordering (end before start at same z), the solution misses it
    
    W, L = 2, 2
    N = 1
    # Single block covering full area
    blocks = [(0, 0, 0, 2, 2, 1)]
    
    # Format output
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Ensure size limit (not specified, but safe assumption)
    assert len(data.encode()) <= 1024 * 1024  # 1MB should be fine
    
    print(data, end='')

if __name__ == "__main__":
    main()
```