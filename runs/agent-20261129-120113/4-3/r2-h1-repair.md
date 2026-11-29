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
    
    # Construction for WA hypothesis: three blocks where coverage appears only in gap
    # Block 1: covers left part of base, from z=0 to z=10
    # Block 2: covers right part of base, from z=20 to z=30
    # Gap: (10, 20) where combined projection covers full WxL but no single block spans it
    W, L = 10000, 10000
    N = 3
    
    # Generate blocks
    blocks = []
    # Block 1: left half
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = W // 2 + 1, L, 10
    blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Block 2: right half
    x1, y1, z1 = W // 2, 0, 20
    x2, y2, z2 = W, L, 30
    blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Block 3: top part (optional, to ensure minimal solution is 2)
    # Actually not needed, but let's add a third block that doesn't help
    x1, y1, z1 = 0, 0, 40
    x2, y2, z2 = W, L, 50
    blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Build input
    data = f"{N} {W} {L}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    # Output
    print(data.rstrip())

if __name__ == "__main__":
    main()
```