import sys
import math

def dist_sq(a, b):
    return (a[0] - b[0])**2 + (a[1] - b[1])**2

def validate():
    data = sys.stdin.read().strip().splitlines()
    if not data:
        sys.exit("empty input")
    
    # Parse N
    try:
        n = int(data[0].strip())
    except:
        sys.exit("first line must be integer N")
    
    if not (3 <= n <= 1200):
        sys.exit("N must be between 3 and 1200 inclusive")
    
    # Parse points
    points = []
    for i in range(1, n + 1):
        if i >= len(data):
            sys.exit(f"expected {n} points, got {i-1}")
        line = data[i].strip()
        if not line:
            sys.exit(f"empty line {i+1}")
        parts = line.split()
        if len(parts) != 2:
            sys.exit(f"line {i+1}: expected 2 integers, got {len(parts)}")
        try:
            x = int(parts[0])
            y = int(parts[1])
        except:
            sys.exit(f"line {i+1}: non-integer coordinates")
        if abs(x) > 10**4 or abs(y) > 10**4:
            sys.exit(f"line {i+1}: coordinate magnitude > 1e4")
        points.append((x, y))
    
    # Check distinctness
    for i in range(n):
        for j in range(i+1, n):
            if points[i] == points[j]:
                sys.exit(f"duplicate point at index {i} and {j}")
    
    # No more lines
    if len(data) > n + 1:
        sys.exit(f"extra lines after {n+1}")
    
    # Now validate output (if any) — but validator reads only input!
    # So nothing more to check here.

if __name__ == "__main__":
    validate()
