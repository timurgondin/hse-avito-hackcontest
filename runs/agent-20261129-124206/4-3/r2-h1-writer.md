```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 1: two blocks that together cover full area,
    # but each individually covers full area, and optimal level is between their z-intervals
    # Block 1: [0, 2] in z, Block 2: [1, 3] in z
    # Both cover full W x L area, so any single block suffices
    # But if we only check z = z1 + 0.5 (i.e., 0.5 and 1.5), then:
    #   at z=0.5: both blocks cover (since 0.5 in [0,2] and [1,3]? No! 0.5 not in [1,3])
    #   Actually: Block1: z in [0,2], Block2: z in [1,3]
    #   At z=0.5: only Block1 covers (0.5 in [0,2])
    #   At z=1.5: both cover (1.5 in [0,2] and [1,3])
    #   At z=2.5: only Block2 covers (2.5 in [1,3])
    # So we need to ensure that at z=0.5 and z=1.5, coverage < W*L, but at z=2.5 coverage = W*L
    # To achieve this: make Block1 not cover full area, only Block2 does.
    # But then minimal set is 1 (Block2), and z=2.5 is in Block2's interval.
    # The key: make Block2's z-interval start at 1, so z=2.5 is in (1,3), but begins list only has z1+0.5 = 0.5 and 1.5.
    # So if Block2 is the only one that covers full area, and its z1=1, then z=2.5 is not in begins.
    # We need to ensure that at z=1.5, coverage < W*L (so both blocks together don't cover full area at z=1.5).
    # Let's design:
    #   Block1: covers [0, 2] in z, and covers only part of area (e.g., left half)
    #   Block2: covers [1, 3] in z, and covers only right half of area
    #   Then at any z in (1,2), both blocks cover, and together they cover full area.
    #   But at z=0.5: only Block1, area = W*L/2 < W*L
    #   At z=1.5: both, area = W*L (if halves don't overlap and cover full)
    #   At z=2.5: only Block2, area = W*L/2 < W*L
    # So z=1.5 is in begins (since Block2's z1=1, so z1+0.5=1.5), and coverage at z=1.5 is full.
    # To avoid z=1.5 being in begins, we need Block2's z1 to be >1.5? No, we want z=2.5 to be the only good level.
    # Let's try:
    #   Block1: z in [0, 1], covers left half
    #   Block2: z in [2, 3], covers right half
    #   Then no z has full coverage! So that's bad.
    # Correct construction: 
    #   Block1: z in [0, 2], covers full area
    #   Block2: z in [1, 3], covers full area
    #   Then at z=0.5: only Block1 -> full coverage (area=W*L) -> solution found with 1 block
    # So to avoid that, make Block1 not cover full area at z=0.5.
    # How? Make Block1's footprint smaller? But then it can't cover full area alone.
    # Insight: The coverage at level z is the union of projections of blocks that contain z.
    # We want:
    #   - Block1: z in [0, 2], projection = rectangle A
    #   - Block2: z in [1, 3], projection = rectangle B
    #   - A ∪ B = full rectangle (W x L)
    #   - A ≠ full, B ≠ full
    #   - At z=0.5: only A, area < W*L
    #   - At z=1.5: A ∪ B = full, area = W*L
    #   - At z=2.5: only B, area < W*L
    # So minimal set is 2 blocks (since no single block covers full area), but the level z=1.5 requires 2 blocks.
    # However, if there is a level where only one block covers full area, that would be better.
    # So we need to ensure no single block covers full area, but their union does.
    # Example: W=2, L=2, area=4.
    #   Block1: [0,2]x[0,1] (bottom half), z in [0,2]
    #   Block2: [0,2]x[1,2] (top half), z in [1,3]
    #   Then at z=1.5: both blocks cover, union = full 2x2=4.
    #   At z=0.5: only Block1, area=2<4
    #   At z=2.5: only Block2, area=2<4
    #   So minimal set is 2 blocks, and the level z=1.5 is in begins (Block2's z1=1, so z1+0.5=1.5).
    # To avoid z=1.5 being in begins, we need Block2's z1 to be >1.5? But then Block2 starts at z=2, so at z=1.5 it's not present.
    # Let's try:
    #   Block1: z in [0, 1.5], covers bottom half [0,2]x[0,1]
    #   Block2: z in [1.5, 3], covers top half [0,2]x[1,2]
    #   Then at z=1.5: both blocks? If intervals are [0,1.5] and [1.5,3], then at z=1.5 both include it (since z1 <= z < z2? Or z1 < z <= z2? The problem says "z1 < z2", and blocks are