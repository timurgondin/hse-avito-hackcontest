import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    N = random.choice([1, 2, 3, 4, 5])
    W = random.randint(1, 10)
    L = random.randint(1, 10)
    
    blocks = []
    used_regions = []
    
    for _ in range(N):
        while True:
            x1 = random.randint(0, W - 1)
            x2 = random.randint(x1 + 1, W)
            y1 = random.randint(0, L - 1)
            y2 = random.randint(y1 + 1, L)
            z1 = random.randint(0, 100)
            z2 = random.randint(z1 + 1, z1 + random.randint(1, 100))
            
            intersect = False
            for (bx1, by1, bz1, bx2, by2, bz2) in used_regions:
                dx = max(0, min(x2, bx2) - max(x1, bx1))
                dy = max(0, min(y2, by2) - max(y1, by1))
                dz = max(0, min(z2, bz2) - max(z1, bz1))
                if dx > 0 and dy > 0 and dz > 0:
                    intersect = True
                    break
            
            if not intersect:
                used_regions.append((x1, y1, z1, x2, y2, z2))
                blocks.append((x1, y1, z1, x2, y2, z2))
                break
    
    # Пример 1: один блок, полностью покрывающий W×L
    if N == 1 and random.random() < 0.4:
        blocks[0] = (0, 0, 0, W, L, random.randint(1, 10))
    
    # Пример 2: два блока без соприкосновения по z
    if N == 2 and random.random() < 0.4:
        mid_y = L // 2
        blocks[0] = (0, 0, 0, W, mid_y, 5)
        blocks[1] = (0, mid_y, 10, W, L, 15)  # z-разрыв: 5 < 10, нет соприкосновения
    
    # Дополнительный случай: два блока, образующих сплошной слой (YES)
    if N == 2 and random.random() < 0.3:
        mid_y = L // 2
        h = random.randint(5, 15)
        blocks[0] = (0, 0, 0, W, mid_y, h)
        blocks[1] = (0, mid_y, 0, W, L, h)  # z-интервалы совпадают, касание по y=mid_y
    
    # Случай: два блока, касающихся по грани и образующих сплошной слой (YES)
    if N == 2 and random.random() < 0.3:
        # Блоки касаются по грани y=const, и z-интервалы совпадают
        h = random.randint(5, 15)
        blocks[0] = (0, 0, 0, W, 1, h)
        blocks[1] = (0, 1, 0, W, L, h)  # y2_0 = y1_1 = 1, z-интервалы совпадают
    
    print(N, W, L)
    for (x1, y1, z1, x2, y2, z2) in blocks:
        print(x1, y1, z1, x2, y2, z2)

if __name__ == "__main__":
    main()