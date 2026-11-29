```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two non-intersecting blocks, each covering full W*L area,
    # but overlapping in z so that at some z-interval both are present.
    # First block: [0, 5), second: [3, 8), both cover [0, W] x [0, L]
    W = random.randint(1, 10)
    L = random.randint(1, 10)
    N = 2
    
    # Ensure blocks don't intersect: use disjoint x-ranges
    # Block 1: x in [0, W//2+1), Block 2: x in [W//2+1, W]
    x_mid = W // 2 + 1
    
    z1_1, z2_1 = 0, 5
    z1_2, z2_2 = 3, 8
    
    # Ensure non-intersection: disjoint x-ranges
    block1 = (0, 0, z1_1, x_mid, L, z2_1)
    block2 = (x_mid, 0, z1_2, W, L, z2_2)
    
    # Output
    lines = [f"{N} {W} {L}"]
    lines.append(f"{block1[0]} {block1[1]} {block1[2]} {block1[3]} {block1[4]} {block1[5]}")
    lines.append(f"{block2[0]} {block2[1]} {block2[2]} {block2[3]} {block2[4]} {block2[5]}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```