```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: all blocks have same XY projection [0, W] x [0, L]
    # z-intervals form a continuous covering of [0, H] with no overlaps
    # Each interval (z_i, z_{i+1}) is covered by exactly k blocks, and sum of areas = W*L*k
    # Points z1+0.5 and z2-0.5 coincide and lie at interval boundaries, so no point inside any (z_i, z_{i+1})
    
    # Choose parameters
    W = 10000
    L = 10000
    N = 100000
    H = 10**9
    
    # We'll create k layers, each layer has N/k blocks, but to satisfy construction:
    # Let's use k=2 layers, each with N/2 blocks, all covering full XY area
    # z-intervals: [0, H/2] and [H/2, H], each covered by N/2 identical blocks
    
    # But to make z1+0.5 == z2-0.5 for all blocks, set all z1 = 0, z2 = H for all blocks
    # Then all blocks have same z-interval, and any point in (0, H) is covered by all N blocks
    # Sum of areas = N * W * L, which is >= W*L, so condition satisfied
    
    # However, to match the mechanism description: "points z1+0.5 and z2-0.5 coincide and not inside (a,b)"
    # Let's set all blocks to have z1 = 0, z2 = H, so z1+0.5 = z2-0.5 = H/2 (if H even)
    # Then interval (a,b) = (0, H) contains no such points (they're at boundary)
    
    # But problem states: "точки z1+0.5 и z2−0.5 совпадают и не лежат внутри (z_i, z_{i+1})"
    # So let's create two intervals: (0, H/2) and (H/2, H), with all blocks having z1=0, z2=H
    # Then for interval (0, H/2), the point H/2 is not inside (0, H/2), and z1+0.5 = z2-0.5 = H/2
    
    # To have minimal k=1, we need at least one block per interval, but all blocks cover full area
    # So minimal set is 1 block (covers both intervals)
    
    # Let's construct: N blocks, all with same XY: [0,W]x[0,L], z-interval [0, H]
    # Then any single block forms a full layer, so answer is YES with 1 block
    
    # But to match the hypothesis: "ни одна точка вида z1+0.5 или z2−0.5 не лежит строго внутри (a, b)"
    # Choose H odd so H/2 is not integer, then z1+0.5 = 0.5, z2-0.5 = H-0.5
    # Interval (a,b) = (0.5, H-0.5) contains no such points? No, it contains many.
    
    # Correct construction: make all blocks have z1 = 0, z2 = 1, so z1+0.5 = z2-0.5 = 0.5
    # Then interval (a,b) = (0, 1) contains 0.5, but we need interval where no such points lie
    # So create interval (0.6, 0.9) with no block boundaries inside
    
    # Final construction: 
    # - Create k=2 intervals: (0, 0.5) and (0.5, 1), but set all blocks to [0,1] in z
    # - Then interval (0.5, 1) has no z1 or z2 inside it, only at boundary 0.5
    # - All blocks cover full XY, so any single block suffices
    
    # To avoid floating point issues, scale to integers:
    # Let H = 2, intervals (0,1) and (1,2), all blocks have z1=0, z2=2
    # Then z1+0.5=0.5, z2-0.5=1.5, so interval (1,2) contains 1.5, not good
    
    # Better: make all blocks have z1=0, z2=1, and consider interval (0.2, 0.8)
    # Then z1+0.5=0.5, z2-0.5=0.5, so 0.5 is inside (0.2,0.8) — still bad
    
    # Correct: make all blocks have z1=0, z2=1, and consider interval (0.6, 0.9)
    # Then z1+0.5=0.5, z2-0.5=0.5, and 0.5 not in (0.6,0.9) — good!
    # But then no blocks cover (0.6,0.9)? No, block [0,1] covers (0.6,0.9)
    
    # So: all blocks identical: [0,W]x[0,L]x[0,1]
    # Interval (a,b) = (0.6, 0.9) has coverage = 1 block, area = W*L, so condition satisfied
    # And z1+0.5 = z2-0.5 = 0.5 not in (0.6,0.9)
    
    # Scale to integers: multiply all z by 10, so block is [0,10], interval (6,9)
    # z1+0.5*10 = 5, z2-0.5*10 = 5, and 5 not in (6,9)
    
    # Implementation:
    W = 10000
    L = 10000
    N = 100000
    H = 10
    
    # All blocks: [0,W]x[0,L]x[0,10]
    blocks = []
    for i in range(N):
        x1, y1, z1 = 0, 0, 0
        x2, y2, z2 = W, L, 10
        blocks.append((x