```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Generate a valid test case where minimal covering requires blocks with high z1
    # Construction: N=2, W=L=10, blocks with non-overlapping projections but covering needed at high z
    # Block 1: covers [0,0,0] to [10,10,5] (z-range [0,5])
    # Block 2: covers [0,0,5] to [10,10,10] (z-range [5,10])
    # At z in [5,5] (a plane), both blocks contribute, but we need both to cover full area
    
    N = 2
    W = 10
    L = 10
    
    # Block 1: z1=0, z2=5
    x1_1, y1_1, z1_1 = 0, 0, 0
    x2_1, y2_1, z2_1 = W, L, 5
    
    # Block 2: z1=5, z2=10 (touching block 1 at z=5)
    x1_2, y1_2, z1_2 = 0, 0, 5
    x2_2, y2_2, z2_2 = W, L, 10
    
    # Build output
    lines = []
    lines.append(f"{N} {W} {L}")
    lines.append(f"{x1_1} {y1_1} {z1_1} {x2_1} {y2_1} {z2_1}")
    lines.append(f"{x1_2} {y1_2} {z1_2} {x2_2} {y2_2} {z2_2}")
    
    data = "\n".join(lines)
    assert len(data.encode()) <= 1024  # well under any limit
    print(data)

if __name__ == "__main__":
    main()
```