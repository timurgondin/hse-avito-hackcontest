import sys

def validate():
    data = sys.stdin.read().splitlines()
    
    # Проверка количества строк: должно быть ровно 2
    if len(data) != 2:
        sys.exit("wrong number of lines")
    
    # Первая строка — число M
    line1 = data[0].strip()
    if not line1:
        sys.exit("first line is empty")
    try:
        M = int(line1)
    except ValueError:
        sys.exit("M is not an integer")
    
    # Условие: M — натуральное число, 1 ≤ M ≤ 10^9
    if M < 1 or M > 10**9:
        sys.exit("M out of range [1, 1e9]")
    
    # Вторая строка — 31 число a_0 ... a_30
    line2 = data[1].strip()
    if not line2:
        sys.exit("second line is empty")
    
    tokens = line2.split()
    if len(tokens) != 31:
        sys.exit("expected exactly 31 numbers in second line")
    
    a = []
    for i, tok in enumerate(tokens):
        try:
            val = int(tok)
        except ValueError:
            sys.exit(f"a_{i} is not an integer")
        
        # Условие: a_i — натуральные числа, не превосходящие 10^9
        if val < 1 or val > 10**9:
            sys.exit(f"a_{i} out of range [1, 1e9]")
        
        a.append(val)
    
    # Все проверки выполнены успешно
    return

validate()
