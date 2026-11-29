```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: two blocks, each covering full W×L area,
    # but optimal solution uses only 1 block, while naive approach (checking z1+0.5)
    # might miss the optimal level or pick wrong block due to ordering.
    # We construct: block1: [0, 2], block2: [1, 3], both full coverage.
    # Minimal solution: 1 block. But if code only checks z1+0.5 = 0.5 and 1.5,
    # it may find both blocks at z=1.5, but due to ordering or logic error,
    # it might output 2 blocks instead of 1.
    
    # To guarantee WA, we ensure:
    # - Two blocks, both full coverage (x1=0, x2=W, y1=0, y2=L)
    # - z1 ranges such that z1+0.5 for first block is 0.5, second is 1.5
    # - At z=1.5, both blocks cover, but at z=2.5 only second block covers
    # - Code may incorrectly think 2 blocks are needed because it checks only z1+0.5
    #   and finds coverage at z=1.5 with 2 blocks, missing that z=2.5 has 1 block.
    
    # But to make it WA, we need the code to output 2 blocks when 1 suffices.
    # So we make the code check only z1+0.5 and pick the first level where coverage is full.
    # If it checks z=0.5 first (block1 only), coverage is full (1 block), so it would output 1.
    # To force WA, we need the code to skip z=0.5 and find z=1.5 first.
    # How? By making block1 not cover full area at z=0.5? No, it does.
    
    # Alternative: make block1 not full coverage, but block2 full coverage.
    # But problem states: "minimal number of blocks", so if one block covers full area, answer=1.
    # So to force WA, we need a case where:
    # - No single block covers full area
    # - But two blocks together cover full area at some level
    # - Code checks only z1+0.5 and finds a level where coverage is full with > minimal blocks
    
    # Better construction: three blocks
    # Block1: [0, 1] × [0, L] × [0, 2], covers left half
    # Block2: [W/2, W] × [0, L] × [0, 2], covers right half
    # Block3: [0, W] × [0, L] × [1, 3], full coverage
    # At z=1.5: all three blocks cover, but minimal is 1 (block3).
    # If code checks z1+0.5 in order: 0.5, 0.5, 1.5
    # At z=0.5: blocks 1 and 2 cover (2 blocks), full coverage → code may output 2 blocks
    # But minimal is 1 (block3 at z=1.5 or z=2.5).
    
    # Let's build this:
    # N=3, W=10, L=10
    # Block1: 0 0 0 5 10 2
    # Block2: 5 0 0 10 10 2
    # Block3: 0 0 1 10 10 3
    
    # But to make it general and seed-dependent, we'll generate:
    # - W, L: small (e.g., 10, 10)
    # - Block1: left half, z in [0, 2]
    # - Block2: right half, z in [0, 2]
    # - Block3: full, z in [1, 3]
    
    W = 10
    L = 10
    N = 3
    
    # Randomize slightly for variety, but keep structure
    # Block1: [0, W//2] × [0, L] × [0, 2]
    # Block2: [W//2, W] × [0, L] × [0, 2]
    # Block3: [0, W] × [0, L] × [1, 3]
    
    blocks = [
        (0, 0, 0, W//2, L, 2),
        (W//2, 0, 0, W, L, 2),
        (0, 0, 1, W, L, 3)
    ]
    
    # Output
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Ensure no extra spaces/newlines
    data = data.strip()
    assert len(data.encode()) <= 1000  # well under any limit
    print(data)

if __name__ == "__main__":
    main()
```