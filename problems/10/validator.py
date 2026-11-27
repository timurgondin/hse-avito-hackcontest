import sys

def main():
    data = sys.stdin.read()
    lines = data.splitlines()
    
    if len(lines) < 1:
        sys.exit("empty input")
    
    first_line = lines[0].split()
    if len(first_line) != 3:
        sys.exit("first line must contain exactly 3 integers")
    
    try:
        N = int(first_line[0])
        px = int(first_line[1])
        py = int(first_line[2])
    except ValueError:
        sys.exit("first line must contain integers")
    
    if not (1 <= N <= 90000):
        sys.exit("N must be between 1 and 90000 inclusive")
    
    if abs(px) > 10**4 or abs(py) > 10**4:
        sys.exit("point coordinates must satisfy |x|, |y| <= 10^4")
    
    if len(lines) != 1 + N:
        sys.exit(f"expected {1 + N} lines, got {len(lines)}")
    
    for i in range(1, 1 + N):
        line = lines[i]
        parts = line.split()
        if len(parts) != 2:
            sys.exit(f"line {i+1} must contain exactly 2 integers")
        try:
            x = int(parts[0])
            y = int(parts[1])
        except ValueError:
            sys.exit(f"line {i+1} must contain integers")
        
        if abs(x) > 10**4 or abs(y) > 10**4:
            sys.exit(f"vertex coordinates at line {i+1} must satisfy |x|, |y| <= 10^4")

if __name__ == "__main__":
    main()
