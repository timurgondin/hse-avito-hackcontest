import sys

def validate():
    data = sys.stdin.read().split()
    idx = 0
    
    # first token: t — число наборов
    if idx >= len(data):
        sys.exit("missing t")
    t = int(data[idx]); idx += 1
    if not (1 <= t <= 10**4):
        sys.exit("t out of range [1, 10^4]")
    
    total_n = 0
    for _ in range(t):
        # n — длина массива
        if idx >= len(data):
            sys.exit("missing n for test case")
        n = int(data[idx]); idx += 1
        if not (2 <= n <= 2 * 10**5):
            sys.exit("n out of range [2, 2*10^5]")
        
        # next n integers: array elements
        if idx + n > len(data):
            sys.exit("not enough elements in array")
        arr = [int(data[idx + i]) for i in range(n)]
        idx += n
        
        # each a_i: 0 <= a_i < 2^18
        for x in arr:
            if not (0 <= x < 2**18):
                sys.exit("a_i out of range [0, 2^18)")
        
        total_n += n
    
    # сумма n по всем наборам <= 200000
    if total_n > 2 * 10**5:
        sys.exit("sum of n exceeds 2*10^5")

if __name__ == "__main__":
    validate()
