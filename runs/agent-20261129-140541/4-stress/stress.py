import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Test types: 0=NO (disjoint in x), 1=YES (single block), 2=YES (stacked), 3=NO (z-gap), 4=NO (partial coverage)
    test_type = random.choice([0, 1, 2, 3, 4])
    
    # Small sizes: W, L in [1, 8], N in [1, 10]
    W = random.randint(1, 8)
    L = random.randint(1, 8)
    N = random.randint(1, 10)
    
    blocks = []
    
    if test_type == 0:
        # Two blocks side-by-side in x, no full coverage in any z-slice
        W = 8; L = 8
        blocks = [(0, 0, 0, 4, 8, 5), (4, 0, 5, 8, 8, 10)]
        N = 2
    
    elif test_type == 1:
        # Single block fills entire floor
        W = random.randint(1, 8)
        L = random.randint(1, 8)
        z2 = random.randint(1, 10)
        blocks = [(0, 0, 0, W, L, z2)]
        N = 1
    
    elif test_type == 2:
        # Two blocks stacked vertically, same footprint → full layer
        w = random.randint(1, W)
        l = random.randint(1, L)
        z_mid = random.randint(1, 9)
        z2 = z_mid + random.randint(1, 5)
        blocks = [
            (0, 0, 0, w, l, z_mid),
            (0, 0, z_mid, w, l, z2)
        ]
        N = 2
    
    elif test_type == 3:
        # Two blocks same footprint, but with z-gap → NO
        w = random.randint(1, W)
        l = random.randint(1, L)
        z1 = random.randint(0, 2)
        z2 = z1 + random.randint(2, 4)  # gap >=1
        z3 = z2 + random.randint(1, 3)
        blocks = [
            (0, 0, 0, w, l, z1),
            (0, 0, z2, w, l, z3)
        ]
        N = 2
    
    elif test_type == 4:
        # Partial coverage: two blocks with overlapping projection, but not full WxL
        # Example: both cover only part of floor, no way to get full layer
        w = random.randint(1, W - 1)
        l = random.randint(1, L - 1)
        z2 = random.randint(1, 5)
        blocks = [
            (0, 0, 0, w, l, z2),
            (W - w, L - l, 0, W, L, z2)
        ]
        N = 2
    
    # Ensure z2 > z1 for all blocks — our construction guarantees it
    # Re-check to be safe
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        if not (z1 < z2):
            # Force correction: swap if needed (rare)
            z1, z2 = z2, z1
            blocks[i] = (x1, y1, z1, x2, y2, z2)
    
    # Output
    print(N, W, L)
    for b in blocks:
        print(*b)

if __name__ == "__main__":
    main()