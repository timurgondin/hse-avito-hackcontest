```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 2: minimal set not at first layer where tmp == w*l
    # W=2, L=1, N=3
    # Layer z in [0,1): blocks 1 and 2 cover full width (2x1), need 1 block
    # Layer z in [1,2): block 3 covers only part (1x1), need 2 blocks to cover 2x1
    # So minimal is 1 block at first layer, but if solution stops at first i where tmp==w*l,
    # it might be tricked into thinking it needs more blocks if order is wrong
    
    # Let's construct a case where:
    # - First layer (z in [0,1)): block 1 covers [0,1]x[0,1], block 2 covers [1,2]x[0,1]
    # - Second layer (z in [1,2)): block 3 covers [0,2]x[0,1] (full coverage)
    # But if blocks are ordered as [block3, block1, block2], then:
    # - After block3: tmp=2 (full coverage), so solution stops with 1 block
    # But if blocks are ordered as [block1, block2, block3], then:
    # - After block1: tmp=1
    # - After block2: tmp=2 -> solution stops with 2 blocks (wrong!)
    
    # So we need to ensure that the first layer where coverage becomes full has more blocks
    # than some later layer. Let's make:
    # Layer 0: blocks 1 and 2 (each 1x1, side by side) -> need 2 blocks
    # Layer 1: block 3 (2x1) -> need 1 block
    
    W, L = 2, 1
    N = 3
    
    # Block 1: [0,1]x[0,1]x[0,1]
    b1 = (0, 0, 0, 1, 1, 1)
    # Block 2: [1,2]x[0,1]x[0,1]
    b2 = (1, 0, 0, 2, 1, 1)
    # Block 3: [0,2]x[0,1]x[1,2]
    b3 = (0, 0, 1, 2, 1, 2)
    
    # Order blocks so that first two blocks (1 and 2) come before block 3
    blocks = [b1, b2, b3]
    
    # Build input
    lines = [f"{N} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks, 1):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    data = "\n".join(lines) + "\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```