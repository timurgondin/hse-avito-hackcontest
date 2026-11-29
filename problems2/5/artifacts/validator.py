import sys

def validate():
    data = sys.stdin.read()
    if len(data.encode('utf-8')) > 10 * 1024 * 1024:
        sys.exit("input too large")

    lines = data.strip().splitlines()
    if not lines:
        sys.exit("empty input")

    try:
        t = int(lines[0])
    except ValueError:
        sys.exit("first line not integer")
    if not (1 <= t <= 10000):
        sys.exit("t out of range [1, 10^4]")

    idx = 1
    for _ in range(t):
        if idx >= len(lines):
            sys.exit("missing n for test case")
        try:
            n = int(lines[idx])
        except ValueError:
            sys.exit("n not integer")
        idx += 1

        if not (2 <= n <= 200000):
            sys.exit("n out of range [2, 2*10^5]")

        if idx >= len(lines):
            sys.exit("missing array for test case")
        arr_line = lines[idx].split()
        idx += 1

        if len(arr_line) != n:
            sys.exit("array length != n")

        for s in arr_line:
            try:
                x = int(s)
            except ValueError:
                sys.exit("array element not integer")
            if not (0 <= x < 2**18):
                sys.exit("a_i out of range [0, 2^18)")

    if idx != len(lines):
        sys.exit("extra lines/tokens in input")

validate()
