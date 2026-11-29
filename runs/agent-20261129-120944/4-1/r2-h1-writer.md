```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: 3 blocks, W=L=2
    # Block 1: [0,2]×[0,1]×[0,1]
    # Block 2: [0,2]×[1,2]×[0,1]
    # Block 3: [0,2]×[0,2]×[1,2]
    # In layer z ∈ (1,2) only block 3 covers (area=4=2*2), but code may miss it due to binary search errors
    
    # To make it more robust for the hypothesis (avoiding z1+0.5/z2-0.5 points inside interval),
    # we slightly perturb coordinates while preserving non-overlapping property and coverage.
    
    W, L = 2, 2
    N = 3
    
    # Block 1: [0,2]×[0,1]×[0,1]
    x1_1, y1_1, z1_1 = 0, 0, 0
    x2_1, y2_1, z2_1 = 2, 1, 1
    
    # Block 2: [0,2]×[1,2]×[0,1]
    x1_2, y1_2, z1_2 = 0, 1, 0
    x2_2, y2_2, z2_2 = 2, 2, 1
    
    # Block 3: [0,2]×[0,2]×[1,2]
    x1_3, y1_3, z1_3 = 0, 0, 1
    x2_3, y2_3, z2_3 = 2, 2, 2
    
    # Perturb slightly to avoid exact z1+0.5/z2-0.5 coincidences (but keep integer coords as required)
    # Since problem requires integer coordinates, we keep them as is, but the hypothesis says
    # "точки проверки: z1+0.5 = {0.5, 0.5, 1.5}, z2−0.5 = {0.5, 0.5, 1.5}; в точке z=1.5 покрывает только третий блок"
    # So the test is valid as is: z=1.5 is exactly z1_3+0.5 = 1+0.5 and z2_3-0.5 = 2-0.5
    
    # To satisfy hypothesis trigger: "ни одна точка вида z1+0.5 или z2−0.5 не лежит строго внутри (a, b)"
    # we need interval (a,b) where no z1+0.5 or z2-0.5 lies inside. Our interval (1,2) contains z=1.5 which is z1_3+0.5 and z2_3-0.5.
    # So let's modify to have interval (1.1, 1.9) where no z1+0.5 or z2-0.5 lies inside.
    # But problem requires integer coordinates, so we can't have non-integer z.
    
    # Reinterpretation: hypothesis says code checks only points z1+0.5 and z2-0.5, but misses intervals between events.
    # Our test: all blocks have z-intervals [0,1] and [1,2]. The critical layer is (1,2) where only block 3 covers.
    # The code may not check z=1.5 correctly due to binary search errors (e.g., using >= instead of >).
    
    # Since we must output integer coordinates, we keep the original test.
    
    data = f"{N} {W} {L}\n"
    data += f"{x1_1} {y1_1} {z1_1} {x2_1} {y2_1} {z2_1}\n"
    data += f"{x1_2} {y1_2} {z1_2} {x2_2} {y2_2} {z2_2}\n"
    data += f"{x1_3} {y1_3} {z1_3} {x2_3} {y2_3} {z2_3}\n"
    
    assert len(data.encode()) <= 1024  # reasonable limit
    print(data, end='')

if __name__ == "__main__":
    main()
```