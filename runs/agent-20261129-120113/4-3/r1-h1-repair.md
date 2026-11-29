```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    a, c, m = 1103515245, 12345, 2**31
    def rand():
        nonlocal seed
        seed = (a * seed + c) % m
        return seed
    
    # Construction for hypothesis: three blocks, covering W*L only in interval between z2 and z3
    # Block 1: covers left half of base, low height
    # Block 2: covers right half of base, medium height
    # Block 3: covers full base, high height, but only overlaps with 1 and 2 in the gap
    
    W, L = 1000, 1000
    N = 3
    
    # Block 1: [0, W/2] x [0, L] x [0, 100]
    x1_1, y1_1, z1_1 = 0, 0, 0
    x2_1, y2_1, z2_1 = W//2, L, 100
    
    # Block 2: [W/2, W] x [0, L] x [0, 200]
    x1_2, y1_2, z1_2 = W//2, 0, 0
    x2_2, y2_2, z2_2 = W, L, 200
    
    # Block 3: [0, W] x [0, L] x [150, 300]
    x1_3, y1_3, z1_3 = 0, 0, 150
    x2_3, y2_3, z2_3 = W, L, 300
    
    data = f"{N} {W} {L}\n"
    data += f"{x1_1} {y1_1} {z1_1} {x2_1} {y2_1} {z2_1}\n"
    data += f"{x1_2} {y1_2} {z1_2} {x2_2} {y2_2} {z2_2}\n"
    data += f"{x1_3} {y1_3} {z1_3} {x2_3} {y2_3} {z2_3}\n"
    
    # Verify size constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 10**6
    
    print(data, end='')

if __name__ == "__main__":
    main()
```