```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: create a case where minimal solution requires skipping some blocks
    # in the middle of sorted events. We'll use 2*n events (start/end for each block)
    # and ensure that the minimal covering set appears only after processing many events.
    
    # Strategy: create a narrow vertical corridor (small width/height in x,y) that
    # requires many thin blocks stacked vertically to cover W*L area.
    # But some blocks in the middle are "bad" (don't help cover the area) and must be skipped.
    
    # Let's make W=10, L=10, and create blocks that form layers at different z-levels.
    # Each layer covers a small rectangle, and we need many layers to cover 100 area.
    # Insert "bad" blocks in the middle that have small coverage but high cost.
    
    W, L = 10, 10
    n = 100  # number of blocks
    
    # We'll create 50 good blocks (each covering 2x2=4 area) and 50 bad blocks (each covering 1x1=1 area)
    # arranged so that the good blocks are at the beginning and end of the z-sorted list,
    # but the minimal solution requires skipping the bad ones in the middle.
    
    blocks = []
    z = 0
    
    # First 50 good blocks: each covers 2x2 area, placed in a grid pattern
    for i in range(50):
        x1 = (i % 5) * 2
        y1 = (i // 5) * 2
        x2 = x1 + 2
        y2 = y1 + 2
        z1 = z
        z2 = z + 1
        z += 1
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Middle 40 bad blocks: each covers 1x1 area, placed randomly in the same z-range
    for i in range(40):
        x1 = random.randint(0, 9)
        y1 = random.randint(0, 9)
        x2 = x1 + 1
        y2 = y1 + 1
        z1 = z
        z2 = z + 1
        z += 1
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Last 10 good blocks: cover remaining area
    for i in range(10):
        x1 = (i % 5) * 2
        y1 = (i // 5) * 2
        x2 = x1 + 2
        y2 = y1 + 2
        z1 = z
        z2 = z + 1
        z += 1
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Output
    data = f"{n} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    assert len(data.encode()) <= 10000
    print(data, end='')

if __name__ == "__main__":
    main()
```