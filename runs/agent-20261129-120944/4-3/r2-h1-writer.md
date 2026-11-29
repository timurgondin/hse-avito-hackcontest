```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: blocks A, B, C
    # A: [0, w/2] x [0, l] x [0, 2)
    # B: [w/2, w] x [0, l] x [0, 2)
    # C: [0, w] x [0, l] x [2, 3)
    # Only C covers full base in (2,3), requiring 1 block
    # Inside A/B: only half coverage, inside A+B+C: 3 blocks but same coverage
    
    # Randomize dimensions within constraints
    W = random.randint(2, 10000)
    L = random.randint(1, 10000)
    # Ensure W is even for clean split
    if W % 2 == 1:
        W += 1
    
    # Block A: left half, z in [0, 2)
    x1_a, y1_a, z1_a = 0, 0, 0
    x2_a, y2_a, z2_a = W // 2, L, 2
    
    # Block B: right half, z in [0, 2)
    x1_b, y1_b, z1_b = W // 2, 0, 0
    x2_b, y2_b, z2_b = W, L, 2
    
    # Block C: full base, z in [2, 3)
    x1_c, y1_c, z1_c = 0, 0, 2
    x2_c, y2_c, z2_c = W, L, 3
    
    # Generate test
    N = 3
    data = f"{N} {W} {L}\n"
    data += f"{x1_a} {y1_a} {z1_a} {x2_a} {y2_a} {z2_a}\n"
    data += f"{x1_b} {y1_b} {z1_b} {x2_b} {y2_b} {z2_b}\n"
    data += f"{x1_c} {y1_c} {z1_c} {x2_c} {y2_c} {z2_c}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 1024  # reasonable size limit
    print(data, end='')

if __name__ == "__main__":
    main()
```