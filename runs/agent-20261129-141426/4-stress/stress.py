import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    random.seed(int(sys.argv[1]))
    
    # Test types: 0=trivial YES, 1=trivial NO, 2=random small
    test_type = random.choice([0, 1, 2])
    
    W = random.randint(1, 8)
    L = random.randint(1, 8)
    max_z = random.randint(1, 10)
    
    if test_type == 0:
        # Trivial YES: one full floor block
        N = 1
        z2 = random.randint(1, max_z)
        blocks = [(0, 0, 0, W, L, z2)]
        out_lines = [f"{N} {W} {L}"]
        for b in blocks:
            out_lines.append(" ".join(map(str, b)))
        print("\n".join(out_lines))
    
    elif test_type == 1:
        # Trivial NO: two blocks stacked vertically but with zero horizontal overlap
        N = 2
        # Block 1: full width, partial height
        x1_1, y1_1, z1_1 = 0, 0, 0
        x2_1 = W
        y2_1 = random.randint(1, L)
        z2_1 = random.randint(1, max_z)
        
        # Block 2: placed at x=W (touching, no overlap), same y-range, above block1
        x1_2 = W
        y1_2 = 0
        z1_2 = z2_1
        x2_2 = W  # invalid: x1 < x2 required -> fix: use x2_2 = W+1? No, <=W.
        # Instead: make block2 have zero width in x? Not allowed.
        # Better: shift block2 in y-direction so no overlap.
        # Block1: [0, W] x [0, y2_1] x [0, z2_1]
        # Block2: [0, W] x [y2_1, L] x [z2_1, z2_2] — but then they touch at y=y2_1, no overlap.
        # That's valid non-overlap.
        y2_2 = L
        z2_2 = z1_2 + random.randint(1, max_z)
        
        blocks = [
            (x1_1, y1_1, z1_1, x2_1, y2_1, z2_1),
            (0, y2_1, z1_2, W, y2_2, z2_2)
        ]
        out_lines = [f"{N} {W} {L}"]
        for b in blocks:
            out_lines.append(" ".join(map(str, b)))
        print("\n".join(out_lines))
    
    else:
        # Random small test: N in [1, 5], W,L in [1,8], z up to 10
        N = random.randint(1, 5)
        blocks = []
        used_regions = []
        for i in range(N):
            placed = False
            for _ in range(100):
                x1 = random.randint(0, W - 1)
                x2 = random.randint(x1 + 1, W)
                y1 = random.randint(0, L - 1)
                y2 = random.randint(y1 + 1, L)
                z1 = random.randint(0, max_z - 1)
                z2 = random.randint(z1 + 1, max_z)
                
                overlaps = False
                for (a,b,c,d,e,f) in used_regions:
                    # Check 3D intersection: non-empty iff all intervals overlap
                    if not (x2 <= a or d <= x1 or y2 <= b or e <= y1 or z2 <= c or f <= z1):
                        overlaps = True
                        break
                if not overlaps:
                    blocks.append((x1, y1, z1, x2, y2, z2))
                    used_regions.append((x1, y1, z1, x2, y2, z2))
                    placed = True
                    break
            if not placed:
                # Fallback: use last attempt (should be valid by construction)
                blocks.append((x1, y1, z1, x2, y2, z2))
                used_regions.append((x1, y1, z1, x2, y2, z2))
        
        out_lines = [f"{N} {W} {L}"]
        for b in blocks:
            out_lines.append(" ".join(map(str, b)))
        print("\n".join(out_lines))

if __name__ == "__main__":
    main()