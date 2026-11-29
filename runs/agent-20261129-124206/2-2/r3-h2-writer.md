```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Deterministic worst-case: points on a line with step 1
    # Use seed to vary the line orientation and offset while preserving worst-case structure
    # We'll use (x_i, y_i) = (a + i*d, b + i*e) where (d,e) is chosen from seed
    # For worst-case, we need points on a straight line with integer coordinates
    # and distances |i-j|*step, so that for R >= 600, all pairs with |i-j| < 1200 are within 2R
    
    # Use seed to pick orientation and offset
    a = (seed % 1000) - 500
    b = ((seed // 1000) % 1000) - 500
    # Direction vector: (1, 0) for simplicity (horizontal line)
    d, e = 1, 0
    
    coords = []
    for i in range(n):
        x = a + i * d
        y = b + i * e
        coords.append((x, y))
    
    # Build test data
    data = f"{n}\n"
    for x, y in coords:
        data += f"{x} {y}\n"
    
    # Ensure we're within reasonable size (n=1200, each line ~10-15 bytes => ~18KB)
    assert len(data.encode()) <= 100000, "Output too large"
    
    print(data, end='')

if __name__ == '__main__':
    main()
```