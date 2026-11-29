```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: two levels, first has more blocks than second
    # Level z=0.5: blocks 1 and 2 (2 blocks, area=100)
    # Level z=1.5: block 3 only (1 block, area=100)
    
    # Block 1: [0,0,0,5,10,1]  -> covers [0,5]x[0,10] at z in [0,1]
    # Block 2: [5,0,0,10,10,1] -> covers [5,10]x[0,10] at z in [0,1]
    # Block 3: [0,0,1,10,10,2] -> covers [0,10]x[0,10] at z in [1,2]
    
    # Events:
    # z=0.0: begin block1, begin block2
    # z=1.0: end block1, end block2, begin block3
    # z=2.0: end block3
    
    # At z in (0,1): blocks 1,2 -> area = 5*10 + 5*10 = 100 (2 blocks)
    # At z in (1,2): block 3 -> area = 10*10 = 100 (1 block)
    
    # To ensure first level found is z=0.5 (with 2 blocks) but optimal is z=1.5 (with 1 block)
    # We need begins sorted by z, so we'll generate events in order
    
    W, L = 10, 10
    N = 3
    
    # Generate events in order: (z, type, block_idx)
    # type: 0=begin, 1=end
    events = [
        (0.0, 0, 0),  # begin block 1
        (0.0, 0, 1),  # begin block 2
        (1.0, 1, 0),  # end block 1
        (1.0, 1, 1),  # end block 2
        (1.0, 0, 2),  # begin block 3
        (2.0, 1, 2),  # end block 3
    ]
    
    # Sort events by z, then by type (begin before end at same z)
    events.sort(key=lambda x: (x[0], x[1]))
    
    # Extract begins for "first found" logic (as in hypothesis)
    # begins = [z for (z, type, idx) in events if type == 0]
    begins = [0.0, 0.0, 1.0]
    
    # But to make it more realistic, we'll use integer coordinates and z-levels
    # Convert to integer: multiply z by 2 to avoid floats
    # Block 1: z in [0,2), Block 2: z in [0,2), Block 3: z in [2,4)
    
    blocks = [
        (0, 0, 0, 5, 10, 2),   # block 1
        (5, 0, 0, 10, 10, 2),  # block 2
        (0, 0, 2, 10, 10, 4),  # block 3
    ]
    
    # Output
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 1024  # safe bound
    
    print(data.strip())

if __name__ == "__main__":
    main()
```