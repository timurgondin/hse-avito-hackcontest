```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 2: two blocks stacked vertically at same (x,y) area
    # Block 1: [0,0,0] to [1,1,z0] (closing at z0)
    # Block 2: [0,0,z0] to [1,1,z1] (opening at z0, covering above)
    # W=1, L=1, so full coverage requires area=1
    # At z=z0: block1 closes (ans drops to 0), block2 opens (ans rises to 1)
    # If close events processed before open events, ans==0 at z0, missing coverage
    
    # Build minimal counterexample with exactly 2 blocks
    W, L = 1, 1
    N = 2
    
    # z0 is critical point; choose z0 randomly in [1, 10^9-1]
    z0 = random.randint(1, 999999999)
    z1 = z0 + random.randint(1, 1000000000 - z0)
    
    # Block 1: from z=0 to z=z0 (covers [0,0,0] to [1,1,z0])
    x1_1, y1_1, z1_1 = 0, 0, 0
    x2_1, y2_1, z2_1 = 1, 1, z0
    
    # Block 2: from z=z0 to z=z1 (covers [0,0,z0] to [1,1,z1])
    x1_2, y1_2, z1_2 = 0, 0, z0
    x2_2, y2_2, z2_2 = 1, 1, z1
    
    # Format: N W L, then N lines of 6 coords
    data = f"{N} {W} {L}\n"
    data += f"{x1_1} {y1_1} {z1_1} {x2_1} {y2_1} {z2_1}\n"
    data += f"{x1_2} {y1_2} {z1_2} {x2_2} {y2_2} {z2_2}\n"
    
    # Verify constraints
    assert 0 <= x1_1 < x2_1 <= W
    assert 0 <= y1_1 < y2_1 <= L
    assert 0 <= z1_1 < z2_1 <= 10**9
    assert 0 <= x1_2 < x2_2 <= W
    assert 0 <= y1_2 < y2_2 <= L
    assert 0 <= z1_2 < z2_2 <= 10**9
    
    # Ensure no intersection between blocks (they touch at z=z0 plane, which is allowed)
    # Blocks are non-overlapping: block1 has z in [0, z0), block2 has z in [z0, z1]
    
    # Output
    print(data, end='')

if __name__ == "__main__":
    main()
```