```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: small case where v[i][3] >= n in reconstruction loop
    # n=3 blocks, W=1, L=1, all stacked vertically at same (x,y) but non-overlapping in z
    # After sorting by z, during reconstruction, v[i][3] (original index) may be >= n
    # due to indexing error in buggy solution
    
    n = 3
    W = 1
    L = 1
    
    # Blocks: [x1, y1, z1, x2, y2, z2]
    # Block 0: [0,0,0,1,1,1]
    # Block 1: [0,0,1,1,1,2]
    # Block 2: [0,0,2,1,1,3]
    blocks = [
        [0, 0, 0, 1, 1, 1],
        [0, 0, 1, 1, 1, 2],
        [0, 0, 2, 1, 1, 3]
    ]
    
    # Shuffle blocks to simulate possible indexing issues in buggy solution
    # but keep original indices for output
    indices = list(range(n))
    random.shuffle(indices)
    
    # Prepare output
    lines = [f"{n} {W} {L}"]
    for idx in indices:
        b = blocks[idx]
        lines.append(" ".join(map(str, b)))
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```