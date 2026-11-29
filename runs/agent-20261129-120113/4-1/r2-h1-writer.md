```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: create interval (a, b) between two events
    # where coverage is complete (area = W*L) but no z1+0.5 or z2-0.5 lies inside
    # We'll use W=L=100, and create blocks that exactly cover [0,100]x[0,100] at some height interval
    # but with all z1 and z2 outside (a,b), so that naive method fails
    
    W, L = 100, 100
    N = 4
    
    # Create 4 blocks that together form a full coverage of the base
    # Block 1: [0,50]x[0,100] at height [1,2]
    # Block 2: [50,100]x[0,100] at height [1,2]
    # Block 3: [0,100]x[0,50] at height [3,4]
    # Block 4: [0,100]x[50,100] at height [3,4]
    # The interval (2,3) has full coverage but no critical points inside
    
    blocks = [
        (0, 0, 1, 50, 100, 2),  # block 1
        (50, 0, 1, 100, 100, 2), # block 2
        (0, 0, 3, 100, 50, 4),   # block 3
        (0, 50, 3, 100, 100, 4)  # block 4
    ]
    
    # Output
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 1024  # reasonable size limit
    
    print(data.strip())

if __name__ == "__main__":
    main()
```