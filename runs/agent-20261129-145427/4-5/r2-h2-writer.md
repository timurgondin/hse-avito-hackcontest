```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA on equal z1/z2 events ordering issue
    # Two blocks: first [0, 5), second [5, 10), but with overlapping projection at z=5
    # However, blocks must not intersect in volume -> projections at same z must not overlap
    # So we create a scenario where coverage appears only *between* events, not at events
    
    # Block1: [0, 5) in z, covers [0,2]x[0,2]
    # Block2: [5, 10) in z, covers [2,4]x[0,2]
    # Block3: [5, 10) in z, covers [0,2]x[2,4]
    # Block4: [5, 10) in z, covers [2,4]x[2,4]
    # Block5: [0, 10) in z, covers [0,4]x[0,4] but only partially (to avoid full coverage at events)
    
    # Actually, to trigger the bug: need coverage only between events, not at events
    # Create two blocks that together cover the area only when both are active (between their events)
    # Block A: [0, 5) in z, covers [0,2]x[0,4] (area=8)
    # Block B: [5, 10) in z, covers [2,4]x[0,4] (area=8)
    # But then at no z-level is the full 16 covered.
    
    # Better: 
    # Block1: [0, 5) in z, covers [0,4]x[0,2] (area=8)
    # Block2: [3, 8) in z, covers [0,4]x[2,4] (area=8)
    # Block3: [5, 10) in z, covers [0,4]x[0,4] (area=16)
    # At z in [5,8): blocks 2 and 3 active -> coverage = 8+16=24 but block2 is subset of block3? No, block2 is [0,4]x[2,4], block3 is [0,4]x[0,4] -> block2 ⊂ block3, so coverage=16.
    # At z in [3,5): blocks 1 and 2 active -> coverage = 8+8=16 (disjoint).
    # At z=5: block1 ends, block2 and block3 active -> coverage=16.
    # So minimum is 1 block (block3), but we want a case where minimum is 2 blocks.
    
    # Final construction:
    # W=L=4, need full coverage 16.
    # Block1: [0, 5) in z, covers [0,2]x[0,4] (area=8)
    # Block2: [0, 5) in z, covers [2,4]x[0,4] (area=8) -> disjoint from block1, together cover full at z in [0,5)
    # Block3: [5, 10) in z, covers [0,4]x[0,2] (area=8)
    # Block4: [5, 10) in z, covers [0,4]x[2,4] (area=8) -> disjoint, cover full at z in [5,10)
    # Block5: [2, 8) in z, covers [0,4]x[0,4] (area=16) -> full coverage alone at z in [5,8)
    
    # Now: at z in [2,5): blocks 1,2,5 active -> coverage=8+8+16=32 but with overlaps
    # Overlaps: block5 covers everything, so coverage=16, count=3
    # At z in [5,8): blocks 3,4,5 active -> coverage=16, count=3
    # At z in [0,2): blocks 1,2 -> coverage=16, count=2
    # At z in [8,10): blocks 3,4 -> coverage=16, count=2
    # So minimum is 2 blocks.
    
    # But to trigger the bug: need a case where coverage appears only *between* events, not at events.
    # Create:
    # Block1: [0, 5) in z, covers [0,2]x[0,4] (area=8)
    # Block2: [5, 10) in z, covers [2,4]x[0,4] (area=8)
    # Block3: [5, 10) in z, covers [0,2]x[0,4] (area=8)  # same as block1 but later
    # Block4: [0, 5) in z, covers [2,4]x[0,4] (area=8)  # same as block2 but earlier
    
    # Now at z in [0,5): blocks 1,2,4 active -> coverage = 8 (block1) + 8 (block4) = 16 (disjoint)
    # At z in [5,10): blocks 1 ends, blocks 2,3 active -> coverage = 8 (block2) + 8 (block3) = 16 (disjoint)
    # So minimum is 2 blocks at any z-interval.
    
    # To get coverage only between events: 
    # Block1: [0, 5) in z, covers [0,2]x[0,4] (area=8)
    # Block2: [5, 10) in z, covers [2,4]x[0,4] (area=8)
    # Block3: [3, 8) in z, covers [0,4]x[0,4] (area=16)  # full coverage alone in [5,8)
    # So minimum is 1 block (block3), not 2.
    
    # Correct construction for WA:
    # Block1: [0, 5) in z, covers [0,2]x[0,4] (area=8)
    # Block2: [5, 10) in z, covers [2,4]x[0,4] (area=8)
    # Block3: [5, 10) in z, covers [0,2]x[0,4] (area=8)
    # Block4: [0, 5) in z, covers [2,4]x[0,4] (area=8)
    # Block5: [2, 8) in z, covers [0,4]x[0,4] (area=16)
    
    # Now, at z in [2,5): blocks 1,2,4,5 active -> coverage=16 (block5 covers all), count=4
    # At z in [5,8): blocks 1 ends, blocks 2,3,4,5 active -> coverage=16, count=4
    # At z in [0,2): blocks 1,2,4 -> coverage=8+8=16, count=3
    # At z in [8,10): blocks 2,3 -> coverage=8+8=16, count=2
    # Minimum is 2 blocks.
    
    # But to get coverage only between events, we need:
    # Block1: [0, 5) in z, covers [0,2]x[0,4] (area=8)
    # Block2: [5, 10) in z, covers [2,4]x[0,4] (area=8)
    # Block3: [5, 10) in z, covers [0,2]x[0,4] (area=8)
    # Block4: [0, 5) in z, covers [2,4]x[0,4] (area=8)
    # At z=5: block1 ends, block2 starts -> at exact z=5, only block2 and block4? No, block4 is [0,5), so ends at 5.
    # Events at z=0,5,10. At z=5, block1 and block4 end, block2 and block3 start.
    # At z=5, if we process ends before starts, coverage drops to 0 then jumps to 16.
    # So coverage at z=5 is 0, but between 5 and 5+ε it's 16.
    
    # This is the key: if the wrong solution processes ends before starts at same z, it will miss the coverage.
    
    # Let's build:
    # W = L = 4
    # Block1: (0,0,0,2,4,5)  # [0,5) in z, [0,2]x[0,4]
    # Block2: (2,0,5,4,4,10) # [5,10) in z, [2,4]x[0,4]
    # Block3: (0,0,5,2,4,10) # [5,10) in z, [0,2]x[0,4]
    # Block4: (2,0,0,4,4,5)  # [0,5) in z, [2,4]x[0,4]
    
    # At z in [0,5): blocks 1,4 -> coverage=8+8=16
    # At z in [5,10): blocks 2,3 -> coverage=8+8=16
    # At z=5: if ends processed first, coverage=0; if starts first, coverage=16.
    # Wrong solution: (z, type) with type=0 for end, type=1 for start -> sorted as (5,0) before (5,1)
    # So at z=5, it first removes blocks 1 and 4 (coverage=0), then adds blocks 2 and 3 (coverage=16).
    # It only checks coverage after processing all events at z, so it sees coverage=16 at z=5.
    # But if it checks coverage *during* event processing, it might miss it.
    
    # The bug description says: "неправильное решение обновляет min_blc_cnt только *после* добавления блока"
    # So it only updates when adding, not when removing. But in this case, it would update when adding block2 and block3.
    
    # Another construction: 
    # Block1: [0, 5) in z, covers [0,4]x[0,2] (area=8)
    # Block2: [0, 5) in z, covers [0,4]x[