import sys

def validate_input():
    data = sys.stdin.read()
    if len(data.encode('utf-8')) > 1_000_000:
        sys.exit("INPUT_SIZE_EXCEEDED")
    
    lines = data.strip().splitlines()
    if not lines:
        sys.exit("EMPTY_INPUT")
    
    first_line = lines[0].split()
    if len(first_line) != 3:
        sys.exit("FIRST_LINE_FORMAT")
    
    try:
        N, W, L = map(int, first_line)
    except ValueError:
        sys.exit("FIRST_LINE_NOT_INT")
    
    if not (1 <= N <= 10**5):
        sys.exit("N_OUT_OF_RANGE")
    if not (1 <= W <= 10**4):
        sys.exit("W_OUT_OF_RANGE")
    if not (1 <= L <= 10**4):
        sys.exit("L_OUT_OF_RANGE")
    
    if len(lines) != 1 + N:
        sys.exit("LINE_COUNT_MISMATCH")
    
    blocks = []
    for i in range(1, 1 + N):
        parts = lines[i].split()
        if len(parts) != 6:
            sys.exit(f"BLOCK_{i}_FIELD_COUNT")
        try:
            coords = list(map(int, parts))
        except ValueError:
            sys.exit(f"BLOCK_{i}_NOT_INT")
        
        x1, y1, z1, x2, y2, z2 = coords
        
        if not (0 <= x1 < x2 <= W):
            sys.exit(f"BLOCK_{i}_X_RANGE")
        if not (0 <= y1 < y2 <= L):
            sys.exit(f"BLOCK_{i}_Y_RANGE")
        if not (0 <= z1 < z2 <= 10**9):
            sys.exit(f"BLOCK_{i}_Z_RANGE")
        
        # Проверка непересечения блоков
        for j, (x1j, y1j, z1j, x2j, y2j, z2j) in enumerate(blocks):
            if not (x2 <= x1j or x2j <= x1 or y2 <= y1j or y2j <= y1 or z2 <= z1j or z2j <= z1):
                sys.exit(f"BLOCKS_OVERLAP_{i+1}_AND_{j+1}")
        
        blocks.append(coords)
    
    return N, W, L, blocks

if __name__ == "__main__":
    validate_input()
    sys.exit(0)
