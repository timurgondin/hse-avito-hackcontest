```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: two blocks that together cover full area at low z, but a single block covering full area exists at higher z
    # However, due to event ordering, wrong solution may stop at first full coverage (with 2 blocks) before seeing the 1-block solution
    
    # Let's create: 
    # Block 1: (0,0,0)-(5,10,5)  -> covers left half at z in [0,5)
    # Block 2: (5,0,0)-(10,10,5) -> covers right half at z in [0,5)
    # Block 3: (0,0,5)-(10,10,10) -> covers full area at z in [5,10) with just 1 block
    
    # But to make the wrong solution stop early, we need events ordered so that at z=0+ we get both starts,
    # and the wrong solution sees full coverage with k=2 before processing z=5 where block3 starts
    
    # Actually, to guarantee the wrong solution sees full coverage first, we need block3 to start AFTER the first full coverage is detected
    
    # Let's set:
    # Block 1: (0,0,0)-(5,10,5)
    # Block 2: (5,0,0)-(10,10,5)
    # Block 3: (0,0,10)-(10,10,15)  # starts later, so events: z=0 (start1, start2), z=5 (end1, end2), z=10 (start3)
    
    # At z in (0,5): coverage = 5*10 + 5*10 = 100 = 10*10 -> full coverage with 2 blocks
    # At z in (10,15): coverage = 10*10 = 100 with 1 block
    
    # Wrong solution scanning events in order will see full coverage at z=0+ with k=2 and stop, missing the 1-block solution
    
    W, L = 10, 10
    N = 3
    
    # Block 1: left half
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = 5, 10, 5
    
    # Block 2: right half
    x3, y3, z3 = 5, 0, 0
    x4, y4, z4 = 10, 10, 5
    
    # Block 3: full area but higher
    x5, y5, z5 = 0, 0, 10
    x6, y6, z6 = 10, 10, 15
    
    data = f"{N} {W} {L}\n"
    data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    data += f"{x3} {y3} {z3} {x4} {y4} {z4}\n"
    data += f"{x5} {y5} {z5} {x6} {y6} {z6}\n"
    
    print(data.strip())

if __name__ == "__main__":
    main()
```