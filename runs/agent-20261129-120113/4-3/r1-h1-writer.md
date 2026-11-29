```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 blocks forming coverage only in interval (z2, z3)
    # Block 1: covers left half [0, W/2] x [0, L] at z in [0, 1]
    # Block 2: covers right half [W/2, W] x [0, L] at z in [0, 1]
    # Block 3: covers full base [0, W] x [0, L] at z in [2, 3]
    # Coverage exists only in (1, 2) where block 3 covers everything, but blocks 1&2 don't reach there
    # Actually, we need coverage in (z_a, z_b) where z_a is top of some block, z_b is bottom of another
    # Better construction:
    # Block 1: [0, W/2] x [0, L] x [0, 1]
    # Block 2: [W/2, W] x [0, L] x [1, 2]
    # Block 3: [0, W] x [0, L] x [0.5, 1.5]  -> but coordinates must be integers!
    # So scale everything by 2 to keep integers:
    # Block 1: [0, W] x [0, L] x [0, 1]  -> covers full base at low z
    # Block 2: [0, W] x [0, L] x [2, 3]  -> covers full base at high z
    # Block 3: [0, W/2] x [0, L] x [1, 2] + [W/2, W] x [0, L] x [1, 2] -> but that's 2 blocks
    # Let's use 3 blocks:
    # Block 1: [0, W/2] x [0, L] x [0, 1]
    # Block 2: [W/2, W] x [0, L] x [0, 1]
    # Block 3: [0, W] x [0, L] x [1, 2]
    # Then coverage in (1, 2) is only from block 3 -> full coverage with 1 block, not minimal
    # Correct construction per hypothesis:
    # We need coverage only in interval (z1, z2) where z1 is top of some blocks, z2 is bottom of others
    # Example: 
    # Block 1: [0, W/2] x [0, L] x [0, 1]
    # Block 2: [W/2, W] x [0, L] x [1, 2]
    # Block 3: [0, W] x [0, L/2] x [0, 2]  # covers bottom half across both z-ranges
    # Then:
    # - In [0,1]: blocks 1+3 cover [0,W/2]x[0,L] + [0,W]x[0,L/2] = full? No, top half of right half missing
    # Let's do:
    # Block 1: [0, W/2] x [0, L] x [0, 1]
    # Block 2: [W/2, W] x [0, L] x [1, 2]
    # Block 3: [0, W] x [0, L] x [0.5, 1.5] -> not integer
    # Scale by 2: W=2, L=2, blocks:
    # Block 1: [0,1]x[0,2]x[0,1]
    # Block 2: [1,2]x[0,2]x[1,2]
    # Block 3: [0,2]x[0,1]x[0,2]  # covers bottom half across both
    # Then:
    # - In [0,1]: block1 + block3 = [0,1]x[0,2] + [0,2]x[0,1] = full (since [0,1]x[0,2] already covers left full, block3 adds right bottom)
    # Actually full coverage in [0,1] already.
    # Need case where only in (1,2) we get full coverage:
    # Block 1: [0,1]x[0,2]x[0,1]
    # Block 2: [1,2]x[0,2]x[0,1]
    # Block 3: [0,2]x[0,2]x[1,2]
    # Then:
    # - In [0,1]: blocks 1+2 = full
    # - In (1,2): only block3 = full
    # So minimal is 2 blocks (1+2) or 1 block (3) -> minimal is 1, not interesting.
    # Correct construction per hypothesis description:
    # "два блока покрывают половину основания каждый, но в разных местах, и третий — недостающую часть, при этом полное покрытие достигается только в интервале между z-границами второго и третьего блока"
    # Let's build:
    # W=2, L=2
    # Block 1: [0,1]x[0,2]x[0,1]  # left half, low z
    # Block 2: [1,2]x[0,2]x[2,3]  # right half, high z
    # Block 3: [0,2]x[0,1]x[1,2]  # bottom half, middle z
    # Now check coverage:
    # - z in [0,1]: block1 covers [0,1]x[0,2], block3 covers [0,2]x[0,1] -> union = [0,2]x[0,1] ∪ [0,1]x[0,2] = full? 
    #   [0,1]x[0,2] covers left full, [0,2]x[0,1] covers bottom full -> union = full (since left full + bottom full = all except top-right corner? No: 
    #   [0,1]x[0,2] = all points with x<1, y any
    #   [0,2]x[0,1] = all points with y<1, x any
    #   union