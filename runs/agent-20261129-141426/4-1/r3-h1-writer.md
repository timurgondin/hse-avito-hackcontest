```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 blocks, W=2, L=1
    # Block 1: (0,0,0,2,1,5)   -> covers z in [0,5)
    # Block 2: (0,0,5,2,1,10)  -> covers z in [5,10)
    # Block 3: (0,0,10,2,1,15) -> covers z in [10,15)
    # Only block 3 alone covers full area (2*1=2) at z in (10,15)
    # But naive solution may stop at first z-layer where sum=2, which could be wrong if it finds layer with 2 blocks summing to 2 (impossible here)
    # To make it trigger: make first layer have sum=2 with more blocks than optimal (1)
    # So: add extra blocks that cover same area but in first layer, making sum=2 with 2 blocks
    
    # Let's construct:
    # Layer 1 (z in [0,5)): block1 (area=2) + block4 (area=0? no) -> need two blocks each area=1 that together make 2
    # But blocks must not overlap in 3D. So we can split block1 into two non-overlapping blocks in same z-interval.
    
    # Better: use W=3, L=1, so full area=3
    # Block1: (0,0,0,1,1,5) -> area=1
    # Block2: (1,0,0,2,1,5) -> area=1
    # Block3: (2,0,0,3,1,5) -> area=1
    # Block4: (0,0,5,3,1,10) -> area=3
    # Then layer z in (0,5) has 3 blocks sum=3, layer z in (5,10) has 1 block sum=3
    # Optimal is 1 block, but wrong solution may stop at first layer (3 blocks)
    
    # But problem says blocks don't overlap in 3D, and this is satisfied.
    
    # Let's use W=2, L=2, area=4
    # Layer1 (z in [0,5)): 4 blocks of area 1 each -> sum=4, count=4
    # Layer2 (z in [5,10)): 1 block of area 4 -> sum=4, count=1
    # Optimal=1, wrong solution may pick first layer (4 blocks)
    
    W, L = 2, 2
    N = 5
    
    # Layer 1: 4 blocks of 1x1 each, z in [0,5)
    blocks = [
        (0, 0, 0, 1, 1, 5),   # block1
        (1, 0, 0, 2, 1, 5),   # block2
        (0, 1, 0, 1, 2, 5),   # block3
        (1, 1, 0, 2, 2, 5),   # block4
    ]
    # Layer 2: 1 block of 2x2, z in [5,10)
    blocks.append((0, 0, 5, 2, 2, 10))  # block5
    
    # Output
    lines = [f"{N} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks, 1):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```