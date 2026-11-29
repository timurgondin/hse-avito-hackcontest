```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 2: blocks don't intersect, but their XY-projections partially overlap
    # and sum of projection areas > W*L, yet union = W*L in some horizontal layer
    
    # Build example where:
    # - W = L = 3
    # - Block 1: [0,3]x[0,2]x[0,1]
    # - Block 2: [0,3]x[1,3]x[1,2]
    # - Block 3: [0,3]x[0,3]x[2,3] (full coverage at z in [2,3])
    # But to trigger the bug, we need a layer where:
    # - sum of projection areas = W*L = 9
    # - but union < 9 (partial overlap)
    
    # Let's create a case where:
    # - Block 1: [0,3]x[0,2]x[0,1] (area=6)
    # - Block 2: [0,3]x[1,3]x[0,1] (area=6) -> but they would intersect in 3D (same z-interval)
    # So instead, use different z-layers but ensure that in some layer, two blocks cover overlapping areas
    
    # Better construction:
    # - Block 1: [0,3]x[0,2]x[0,1] (area=6)
    # - Block 2: [0,3]x[1,3]x[1,2] (area=6)
    # - Block 3: [0,3]x[0,3]x[0,2] (area=9) -> but this intersects with both blocks (not allowed)
    
    # Correct construction (non-intersecting blocks):
    # - Block 1: [0,3]x[0,2]x[0,1] (area=6)
    # - Block 2: [0,3]x[1,3]x[2,3] (area=6)
    # - Block 3: [0,3]x[0,3]x[1,2] (area=9)
    # Now in layer z in (1,2), only block 3 covers (area=9=3*3), so it's fine.
    
    # To trigger the bug, we need a layer where:
    # - multiple blocks cover overlapping areas in XY
    # - sum of areas = W*L
    # - but union < W*L
    
    # Let's use:
    # - Block 1: [0,2]x[0,2]x[0,1] (area=4)
    # - Block 2: [1,3]x[0,2]x[0,1] (area=4)
    # - Block 3: [0,3]x[2,3]x[0,1] (area=3)
    # Total area = 4+4+3=11 > 9, union = 2*2 + 2*2 - 1*2 + 3 = 4+4-2+3=9
    # In layer z in (0,1), sum=11, union=9, but code might check sum==9 and fail
    
    # But blocks must not intersect: check z-intervals all same [0,1] -> blocks 1 and 2 would intersect in XY
    # So we need to separate z-intervals:
    # - Block 1: [0,2]x[0,2]x[0,1] (area=4)
    # - Block 2: [1,3]x[0,2]x[1,2] (area=4)
    # - Block 3: [0,3]x[2,3]x[0,2] (area=3)
    # Now in layer z in (0,1): blocks 1 and 3 cover, sum=4+3=7 < 9
    # In layer z in (1,2): blocks 2 and 3 cover, sum=4+3=7 < 9
    
    # Let's try:
    # - Block 1: [0,2]x[0,2]x[0,1] (area=4)
    # - Block 2: [1,3]x[0,2]x[0,1] -> not allowed (intersect with block 1)
    
    # Final correct construction:
    # W = L = 3, N = 3
    # Block 1: [0,2]x[0,2]x[0,1] (area=4)
    # Block 2: [1,3]x[0,2]x[2,3] (area=4)
    # Block 3: [0,3]x[0,3]x[1,2] (area=9)
    # In layer z in (1,2): only block 3 covers (area=9=3*3) -> YES with 1 block
    
    # To create a case where the buggy code fails, we need:
    # - A layer where sum of areas of covering blocks = 9, but union < 9
    # - With non-intersecting blocks
    
    # Let's use:
    # - Block 1: [0,3]x[0,1]x[0,1] (area=3)
    # - Block 2: [0,3]x[1,2]x[0,1] (area=3)
    # - Block 3: [0,3]x[2,3]x[0,1] (area=3)
    # All in same z-layer, no overlap in XY (adjacent), union=9, sum=9 -> fine
    
    # To get partial overlap in XY but non-intersecting in 3D:
    # - Block 1: [0,2]x[0,2]x[0,1] (area=4)
    # - Block 2: [1,3]x[0,2]x[1,2] (area=4)
    # - Block 3: [0,3]x[0,3]x[2,3] (area=9)
    # In layer z in (0,1): only block 1 (area=4 < 9)
    # In layer z in (1,2): only block 2 (area=4 < 9)
    # In layer z in (2,3): only block 3 (area=9) -> YES