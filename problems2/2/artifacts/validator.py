import sys

def validate():
    data = sys.stdin.read()
    # Проверка размера входа: не более 1 МБ
    if len(data.encode()) > 1_000_000:
        sys.exit("input too large (>1MB)")
    
    lines = data.strip().splitlines()
    if not lines:
        sys.exit("empty input")
    
    # Первая строка — N
    try:
        n_line = lines[0].strip()
        if not n_line:
            sys.exit("first line empty")
        N = int(n_line)
    except (ValueError, IndexError):
        sys.exit("first line must be integer N")
    
    # Проверка N по условию: 3 ≤ N ≤ 1200
    if not (3 <= N <= 1200):
        sys.exit("N must be between 3 and 1200 inclusive")
    
    # Далее N строк с координатами
    if len(lines) < N + 1:
        sys.exit(f"expected {N+1} lines, got {len(lines)}")
    
    points = []
    for i in range(1, N + 1):
        line = lines[i].strip()
        if not line:
            sys.exit(f"line {i+1} is empty")
        parts = line.split()
        if len(parts) != 2:
            sys.exit(f"line {i+1}: expected 2 integers, got {len(parts)}")
        try:
            x = int(parts[0])
            y = int(parts[1])
        except ValueError:
            sys.exit(f"line {i+1}: non-integer coordinates")
        # Координаты по модулю ≤ 10^4
        if abs(x) > 10_000 or abs(y) > 10_000:
            sys.exit(f"line {i+1}: coordinates out of range (|coord| <= 10^4)")
        points.append((x, y))
    
    # Проверка: все точки различны
    if len(set(points)) != N:
        sys.exit("points must be distinct")
    
    # Проверка: нет лишних строк
    if len(lines) > N + 1:
        sys.exit(f"extra lines after coordinates: {len(lines) - (N+1)}")

if __name__ == "__main__":
    validate()
