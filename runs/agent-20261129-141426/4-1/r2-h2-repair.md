```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: W=2, L=1, N=3
    # Blocks must not intersect
    # Block 1: (0,0,0,1,1,10) -> covers [0,1]x[0,1]x[0,10]
    # Block 2: (0,0,10,2,1,20) -> covers [0,2]x[0,1]x[10,20]
    # Block 3: (1,0,5,2,1,15) -> covers [1,2]x[0,1]x[5,15]
    
    # Check intersections:
    # Block1 & Block2: z-intervals [0,10] and [10,20] touch at z=10 but don't overlap (z1 < z2 required)
    # Block1 & Block3: x-intervals [0,1] and [1,2] touch at x=1 but don't overlap
    # Block2 & Block3: x-intervals [0,2] and [1,2] overlap on [1,2], y-intervals [0,1] and [0,1] overlap, 
    #                  z-intervals [10,20] and [5,15] overlap on [10,15] -> INTERSECTION!
    
    # Fix: move block3 to z-interval [5,10) to avoid intersection with block2
    # Block3: (1,0,5,2,1,10) -> covers [1,2]x[0,1]x[5,10]
    
    # Now check again:
    # Block1 & Block3: x [0,1] & [1,2] -> no overlap (x2=1 <= x1=1), but need strict < for overlap
    #                  Actually: x_overlap = (1 > 1) and (2 > 0) = False and True = False -> no overlap
    # Block2 & Block3: z [10,20] & [5,10] -> z_overlap = (20>5) and (10>10) = True and False = False -> no overlap
    
    W, L, N = 2, 1, 3
    blocks = [
        (0, 0, 0, 1, 1, 10),
        (0, 0, 10, 2, 1, 20),
        (1, 0, 5, 2, 1, 10)
    ]
    
    # Verify non-overlapping
    for i in range(N):
        for j in range(i+1, N):
            x1_i, y1_i, z1_i, x2_i, y2_i, z2_i = blocks[i]
            x1_j, y1_j, z1_j, x2_j, y2_j, z2_j = blocks[j]
            x_overlap = x2_i > x1_j and x2_j > x1_i
            y_overlap = y2_i > y1_j and y2_j > y1_i
            z_overlap = z2_i > z1_j and z2_j > z1_i
            if x_overlap and y_overlap and z_overlap:
                sys.exit("blocks intersect")
    
    # Output
    lines = [f"{N} {W} {L}"]
    for b in blocks:
        lines.append(f"{b[0]} {b[1]} {b[2]} {b[3]} {b[4]} {b[5]}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```