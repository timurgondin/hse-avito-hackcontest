```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    W, L = 10000, 10000
    
    # Build worst-case: all z1 distinct, each block covers 99% of area (missing a small strip)
    # so no horizontal layer at any z1+0.5 covers full W*L
    # Each block: [x1, x2] × [y1, y2] × [z1, z2] where area = (W-100)*L or W*(L-100)
    # Ensure no overlap: place blocks in a grid pattern with small gaps
    
    data_lines = []
    data_lines.append(f"{n} {W} {L}")
    
    # Use deterministic pseudo-random based on seed
    state = seed
    def rand():
        nonlocal state
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        return state
    
    # Create n blocks in a grid: sqrt(n) rows and sqrt(n) columns
    # Each block covers almost full area but missing a small strip
    # Alternate missing vertical strip (x-direction) and horizontal strip (y-direction)
    
    grid_size = int(n ** 0.5) + 1
    block_width = (W - 100) // grid_size
    block_height = L // grid_size
    
    for i in range(n):
        row = i // grid_size
        col = i % grid_size
        
        # Alternate between vertical and horizontal missing strips
        if i % 2 == 0:
            # Missing vertical strip of width 100 at x = 0..100
            x1 = 100 + col * block_width
            x2 = min(x1 + block_width, W)
            y1 = row * block_height
            y2 = min(y1 + block_height, L)
        else:
            # Missing horizontal strip of height 100 at y = 0..100
            x1 = col * block_width
            x2 = min(x1 + block_width, W)
            y1 = 100 + row * block_height
            y2 = min(y1 + block_height, L)
        
        # Ensure valid coordinates
        if x1 >= x2:
            x1, x2 = 0, W
        if y1 >= y2:
            y1, y2 = 0, L
        
        # Assign distinct z1 values
        z1 = i * 2
        z2 = z1 + 1
        
        data_lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    data = "\n".join(data_lines) + "\n"
    assert len(data.encode()) <= 256 * 1024 * 1024, "Output too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```