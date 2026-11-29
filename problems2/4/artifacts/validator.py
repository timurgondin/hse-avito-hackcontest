import sys

def main():
    data = sys.stdin.read().split()
    if not data:
        sys.exit("empty input")
    
    if len(data) < 3:
        sys.exit("not enough tokens for header")
    
    try:
        N = int(data[0])
        W = int(data[1])
        L = int(data[2])
    except ValueError:
        sys.exit("invalid header numbers")
    
    if not (1 <= N <= 10**5):
        sys.exit("N out of range [1, 1e5]")
    if not (1 <= W <= 10**4):
        sys.exit("W out of range [1, 1e4]")
    if not (1 <= L <= 10**4):
        sys.exit("L out of range [1, 1e4]")
    
    expected_tokens = 3 + 6 * N
    if len(data) != expected_tokens:
        sys.exit(f"expected {expected_tokens} tokens, got {len(data)}")
    
    blocks = []
    idx = 3
    for i in range(N):
        coords = []
        for j in range(6):
            try:
                val = int(data[idx + j])
            except ValueError:
                sys.exit(f"invalid coordinate at token {idx + j}")
            coords.append(val)
        idx += 6
        
        x1, y1, z1, x2, y2, z2 = coords
        
        if not (0 <= x1 < x2 <= W):
            sys.exit(f"block {i+1}: x1,x2 invalid")
        if not (0 <= y1 < y2 <= L):
            sys.exit(f"block {i+1}: y1,y2 invalid")
        if not (0 <= z1 < z2 <= 10**9):
            sys.exit(f"block {i+1}: z1,z2 invalid")
        
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    if N <= 2000:
        for i in range(N):
            x1_i, y1_i, z1_i, x2_i, y2_i, z2_i = blocks[i]
            for j in range(i + 1, N):
                x1_j, y1_j, z1_j, x2_j, y2_j, z2_j = blocks[j]
                if not (x2_i <= x1_j or x2_j <= x1_i):
                    if not (y2_i <= y1_j or y2_j <= y1_i):
                        if not (z2_i <= z1_j or z2_j <= z1_i):
                            sys.exit(f"blocks {i+1} and {j+1} intersect")

if __name__ == "__main__":
    main()
