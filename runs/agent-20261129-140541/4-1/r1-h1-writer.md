```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction for WA on non-integer midpoints: two blocks touching at z=1
    # Block 1: [0,0,0] to [10,10,1] -> z in [0,1]
    # Block 2: [0,0,1] to [10,10,2] -> z in [1,2]
    # They touch exactly at z=1, so coverage at z=1 is full 10x10
    # Wrong solution using midpoints (0.5, 1.5) misses z=1
    n, w, l = 2, 10, 10
    blocks = [
        (0, 0, 0, 10, 10, 1),
        (0, 0, 1, 10, 10, 2)
    ]
    
    lines = [f"{n} {w} {l}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks, 1):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    data = "\n".join(lines) + "\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```