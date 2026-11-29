```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: two blocks stacked vertically, touching at z=5
    # Block 1: [0, 0, 0, 10, 5, 5]  -> covers x in [0,10], y in [0,5], z in [0,5]
    # Block 2: [0, 5, 5, 10, 10, 10] -> covers x in [0,10], y in [5,10], z in [5,10]
    # At z=5: both blocks contribute, but their projections touch only along line y=5 (area=0)
    # So total coverage at z=5 is 10*5 + 10*5 = 100 = W*L (W=10, L=10)
    # At any z<5: only block1 -> area=50
    # At any z>5: only block2 -> area=50
    # Thus, only at exact z=5 do we get full coverage, but typical code checks only interior points like 4.5 and 5.5
    
    W, L = 10, 10
    N = 2
    
    # Generate blocks with fixed positions as per construction
    # Block 1: [0, 0, 0, 10, 5, 5]
    # Block 2: [0, 5, 5, 10, 10, 10]
    
    blocks = [
        (0, 0, 0, 10, 5, 5),
        (0, 5, 5, 10, 10, 10)
    ]
    
    # Build output
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Ensure size constraints (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```