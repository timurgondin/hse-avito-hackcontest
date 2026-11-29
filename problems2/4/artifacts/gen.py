import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    seed = int(sys.argv[1])
    random.seed(seed)

    test_type = random.choice(['yes_chain', 'yes_single', 'no_disjoint', 'no_gap', 'trivial'])

    max_dim = 8 if random.random() < 0.8 else random.randint(9, 30)
    W = random.randint(1, max_dim)
    L = random.randint(1, max_dim)
    H = random.randint(1, max_dim)

    if test_type == 'yes_chain':
        k = random.randint(1, 3)
        blocks = []
        if k == 1:
            x1, y1 = 0, 0
            x2, y2 = W, L
        else:
            if random.random() < 0.5:
                step = max(1, W // k)
                x1, x2 = 0, step
            else:
                step = max(1, L // k)
                y1, y2 = 0, step

        z_base = random.randint(0, max(0, H - 3))
        for i in range(k):
            if k == 1:
                bx1, by1 = 0, 0
                bx2, by2 = W, L
            else:
                if W // k > 0 and random.random() < 0.5:
                    bx1 = i * max(1, W // k)
                    bx2 = (i + 1) * max(1, W // k) if i < k - 1 else W
                    by1, by2 = 0, L
                else:
                    bx1, bx2 = 0, W
                    by1 = i * max(1, L // k)
                    by2 = (i + 1) * max(1, L // k) if i < k - 1 else L

            z1 = z_base + i * random.randint(1, 2)
            z2 = z1 + random.randint(1, 3)
            if z2 > H:
                z2 = H
                z1 = max(0, z2 - random.randint(1, 3))
            blocks.append((bx1, by1, z1, bx2, by2, z2))

        extra = random.randint(0, 2)
        for _ in range(extra):
            while True:
                x1 = random.randint(0, W - 1)
                x2 = random.randint(x1 + 1, W)
                y1 = random.randint(0, L - 1)
                y2 = random.randint(y1 + 1, L)
                z1 = random.randint(0, H - 1)
                z2 = random.randint(z1 + 1, H)
                overlaps = False
                for (bx1, by1, bz1, bx2, by2, bz2) in blocks:
                    if not (x2 <= bx1 or bx2 <= x1 or y2 <= by1 or by2 <= y1 or z2 <= bz1 or bz2 <= bz1):
                        overlaps = True
                        break
                if not overlaps:
                    blocks.append((x1, y1, z1, x2, y2, z2))
                    break

        N = len(blocks)

    elif test_type == 'yes_single':
        N = 1
        z1 = random.randint(0, H - 1)
        z2 = random.randint(z1 + 1, H)
        blocks = [(0, 0, z1, W, L, z2)]

    elif test_type == 'no_disjoint':
        N = 2
        blocks = [
            (0, 0, 0, W // 2, L // 2, random.randint(1, H)),
            (W // 2, L // 2, 0, W, L, random.randint(1, H)),
        ]

    elif test_type == 'no_gap':
        N = 2
        x1, y1 = 0, 0
        x2, y2 = W, L
        z1_1 = 0
        z2_1 = random.randint(1, max(1, H // 2))
        z1_2 = z2_1 + random.randint(1, max(1, H - z2_1))
        z2_2 = z1_2 + random.randint(1, max(1, H - z1_2))
        blocks = [
            (x1, y1, z1_1, x2, y2, z2_1),
            (x1, y1, z1_2, x2, y2, z2_2),
        ]

    else:  # trivial
        N = random.randint(1, 3)
        blocks = []
        for _ in range(N):
            x1 = random.randint(0, W - 1)
            x2 = random.randint(x1 + 1, W)
            y1 = random.randint(0, L - 1)
            y2 = random.randint(y1 + 1, L)
            z1 = random.randint(0, H - 1)
            z2 = random.randint(z1 + 1, H)
            blocks.append((x1, y1, z1, x2, y2, z2))

    print(N, W, L)
    for (x1, y1, z1, x2, y2, z2) in blocks:
        print(x1, y1, z1, x2, y2, z2)

if __name__ == "__main__":
    main()
