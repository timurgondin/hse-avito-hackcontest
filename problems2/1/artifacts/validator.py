import sys

def validate():
    data = sys.stdin.read()
    # Проверка размера входа: "размер входа не превышает 1 Мб"
    encoded = data.encode()
    if len(encoded) > 1024 * 1024:
        sys.exit("input too large")
    
    lines = data.splitlines()
    if len(lines) < 1:
        sys.exit("expected at least 1 line")
    
    n_line = lines[0].strip()
    if not n_line:
        sys.exit("first line is empty")
    try:
        n = int(n_line)
    except ValueError:
        sys.exit("first line is not an integer")
    
    if not (0 <= n <= 10**6):
        sys.exit("N out of range [0, 10^6]")
    
    if n == 0:
        # Допустимо: 1 строка (только N), или 2 строки (N и пустая вторая)
        if len(lines) > 2:
            sys.exit("too many lines for N=0")
        if len(lines) == 2 and lines[1].strip() != "":
            sys.exit("non-empty second line for N=0")
        return
    
    if len(lines) < 2:
        sys.exit("missing second line for N>0")
    
    second_line = lines[1].strip()
    if not second_line:
        sys.exit("second line empty for N>0")
    
    tokens = second_line.split()
    if len(tokens) != n:
        sys.exit(f"expected {n} numbers, got {len(tokens)}")
    
    for i, tok in enumerate(tokens):
        try:
            x = int(tok)
        except ValueError:
            sys.exit(f"token {i} is not an integer")
        if x < -10**9 or x > 10**9:
            sys.exit(f"token {i} out of range [-10^9, 10^9]")

validate()
