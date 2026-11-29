```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA: create case where correct answer is YES with minimal blocks,
    # but wrong approach (checking only z1+0.5 and z2-0.5) fails due to interval coverage issue.
    
    # We'll create a case with two layers that together cover the whole base,
    # but no single layer (at z1+0.5 or z2-0.5) covers the whole base.
    # However, the correct answer should be YES with minimal blocks = 2.
    
    W, L = 10000, 10000
    N = 2
    
    # Block 1: covers left half of base, from z=0 to z=10
    x1_1, y1_1, z1_1 = 0, 0, 0
    x2_1, y2_1, z2_1 = W // 2, L, 10
    
    # Block 2: covers right half of base, from z=5 to z=15
    x1_2, y1_2, z1_2 = W // 2, 0, 5
    x2_2, y2_2, z2_2 = W, L, 15
    
    # In the interval z ∈ (5, 10), both blocks overlap vertically and together cover the whole base.
    # But at z=5.5 (z1_2+0.5), only block 2 is active (z1_2 < 5.5 < z2_2) and it covers only right half.
    # At z=9.5 (z2_1-0.5), only block 1 is active (z1_1 < 9.5 < z2_1) and it covers only left half.
    # So checking only z1+0.5 and z2-0.5 would miss the interval (5,10) where both blocks together cover everything.
    
    data = f"{N} {W} {L}\n"
    data += f"{x1_1} {y1_1} {z1_1} {x2_1} {y2_1} {z2_1}\n"
    data += f"{x1_2} {y1_2} {z1_2} {x2_2} {y2_2} {z2_2}\n"
    
    assert len(data.encode()) <= 256 * 1024 * 1024
    
    print(data, end='')

if __name__ == "__main__":
    main()
```