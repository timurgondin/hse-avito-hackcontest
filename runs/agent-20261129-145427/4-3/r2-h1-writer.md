```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: level z=1 needs 2 blocks, level z=3 needs 1 block
    # Block 1: (0,0,0,5,10,2) - covers left half at low z
    # Block 2: (5,0,0,10,10,2) - covers right half at low z
    # Block 3: (0,0,2,10,10,4) - covers full width at higher z
    
    # Vary coordinates slightly based on seed while preserving the structure
    w, l = 10, 10
    n = 3
    
    # Base construction
    blocks = [
        (0, 0, 0, 5, 10, 2),
        (5, 0, 0, 10, 10, 2),
        (0, 0, 2, 10, 10, 4)
    ]
    
    # Apply small random perturbations to coordinates (keeping integer and non-overlapping)
    # Only modify by ±1 where safe
    for i in range(n):
        x1, y1, z1, x2, y2, z2 = blocks[i]
        # Ensure x1 < x2, y1 < y2, z1 < z2 after perturbation
        if i == 0:  # left block
            dx = random.randint(-1, 0)
            dy = random.randint(-1, 0)
            dz = random.randint(-1, 0)
            x1 = max(0, x1 + dx)
            y1 = max(0, y1 + dy)
            z1 = max(0, z1 + dz)
            x2 = min(x1 + 5, min(w, x2 + random.randint(0, 1)))
            y2 = min(y1 + 10, min(l, y2 + random.randint(0, 1)))
            z2 = min(z1 + 2, min(10**9, z2 + random.randint(0, 1)))
        elif i == 1:  # right block
            dx = random.randint(0, 1)
            dy = random.randint(-1, 0)
            dz = random.randint(-1, 0)
            x1 = max(5, x1 + dx)
            y1 = max(0, y1 + dy)
            z1 = max(0, z1 + dz)
            x2 = min(x1 + (10 - x1), min(w, x2 + random.randint(0, 1)))
            y2 = min(y1 + 10, min(l, y2 + random.randint(0, 1)))
            z2 = min(z1 + 2, min(10**9, z2 + random.randint(0, 1)))
        else:  # top block
            dx = random.randint(-1, 1)
            dy = random.randint(-1, 1)
            dz = random.randint(-1, 1)
            x1 = max(0, x1 + dx)
            y1 = max(0, y1 + dy)
            z1 = max(0, z1 + dz)
            x2 = min(x1 + 10, min(w, x2 + random.randint(-1, 1)))
            y2 = min(y1 + 10, min(l, y2 + random.randint(-1, 1)))
            z2 = min(z1 + 2, min(10**9, z2 + random.randint(-1, 1)))
        
        # Ensure strict inequalities
        if x1 >= x2: x2 = x1 + 1
        if y1 >= y2: y2 = y1 + 1
        if z1 >= z2: z2 = z1 + 1
        
        blocks[i] = (x1, y1, z1, x2, y2, z2)
    
    # Output
    data = f"{n} {w} {l}\n"
    for b in blocks:
        data += f"{b[0]} {b[1]} {b[2]} {b[2]} {b[3]} {b[4]} {b[5]}\n".replace(" {b[2]} ", " ")
    
    # Fix the line formatting: x1 y1 z1 x2 y2 z2
    data = f"{n} {w} {l}\n"
    for b in blocks:
        data += f"{b[0]} {b[1]} {b[2]} {b[3]} {b[4]} {b[5]}\n"
    
    print(data.strip())

if __name__ == "__main__":
    main()
```