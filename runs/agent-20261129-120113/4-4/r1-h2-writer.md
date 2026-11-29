```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two blocks — one full cover (minimal), one partial but larger Z-interval
    # After adding second block, coverage remains full, but minimal set is just first block.
    # However, if solution checks only at event moments (z-coordinates), it may miss that
    # full coverage exists in interval (z1, z2) with only first block active.
    
    # Block 1: full coverage, small Z-interval [0, 1]
    # Block 2: partial coverage, larger Z-interval [0, 2], but doesn't cover full area alone
    
    # To ensure minimal set is just block 1, block 2 must not cover full area.
    # Let W=10, L=10, block1 covers [0,10]x[0,10]x[0,1], block2 covers [0,5]x[0,10]x[0,2]
    
    # But then full coverage only possible with block1 alone (since block2 doesn't cover right half).
    # So minimal set = {block1}, size=1.
    
    # However, if solution checks only at z=0 (start), both blocks active → full coverage.
    # At z=1, only block2 active → no full coverage.
    # At z=1.5, still only block2 active → no full coverage.
    # At z=2, no blocks → no coverage.
    # So full coverage only in [0,1] with block1 only.
    
    # But if solution uses sweep-line and checks coverage at event points only (z=0,1,2),
    # it might see full coverage at z=0 (both blocks active), and think minimal set is 2 blocks,
    # missing that only 1 block suffices in interval (0,1).
    
    # Let's construct such case explicitly:
    # Block 1: (0,0,0) to (W,L,1) — full coverage, height 1
    # Block 2: (0,0,0) to (W//2,L,2) — half coverage, height 2
    
    W = 10
    L = 10
    N = 2
    
    # Block 1: full coverage
    x1_1, y1_1, z1_1 = 0, 0, 0
    x2_1, y2_1, z2_1 = W, L, 1
    
    # Block 2: half coverage, larger Z
    x1_2, y1_2, z1_2 = 0, 0, 0
    x2_2, y2_2, z2_2 = W // 2, L, 2
    
    data = f"{N} {W} {L}\n"
    data += f"{x1_1} {y1_1} {z1_1} {x2_1} {y2_1} {z2_1}\n"
    data += f"{x1_2} {y1_2} {z1_2} {x2_2} {y2_2} {z2_2}\n"
    
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```