```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 2: minimal blocks not in first layer where area = W*L
    # Example: W=2, L=1, 3 blocks where layer (15,20) has 1 block covering full area
    # but earlier layers need 2 blocks
    
    W, L = 2, 1
    n = 3
    
    # Block 1: covers z in [0,10], x in [0,1], y in [0,1] -> area=1
    # Block 2: covers z in [10,20], x in [0,2], y in [0,1] -> area=2 (full coverage)
    # Block 3: covers z in [5,15], x in [0,2], y in [0,1] -> area=2 (full coverage)
    
    # To ensure minimal is 1 block (block 2) in layer (15,20)
    # but earlier layers need 2 blocks (e.g., layer (5,10) needs blocks 1 and 3)
    
    # Adjust coordinates to be non-overlapping and satisfy constraints
    blocks = [
        (0, 0, 0, 1, 1, 10),   # block 1: area=1
        (0, 0, 10, 2, 1, 20),  # block 2: area=2 (full)
        (0, 0, 5, 2, 1, 15)    # block 3: area=2 (full)
    ]
    
    # Output
    lines = [f"{n} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```