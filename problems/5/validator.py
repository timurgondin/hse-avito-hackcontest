import sys

def validate():
    data = sys.stdin.read()
    lines = data.splitlines()
    
    # Проверка: ввод содержит хотя бы одну строку (N)
    if len(lines) == 0:
        sys.exit("empty input")
    
    # Проверка: первая строка — целое число N (0 < N <= 1000)
    try:
        n_line = lines[0].strip()
        if n_line == "":
            sys.exit("first line is empty")
        N = int(n_line)
    except ValueError:
        sys.exit("first line is not an integer")
    
    # Условие: 0 < N <= 1000
    if not (0 < N <= 1000):
        sys.exit("N must satisfy 0 < N <= 1000")
    
    # Проверка: ровно N+1 строка (первая — N, далее N строк с данными)
    if len(lines) != N + 1:
        sys.exit(f"expected {N+1} lines, got {len(lines)}")
    
    # Обрабатываем каждую из N строк
    for i in range(1, N + 1):
        line = lines[i]
        tokens = line.split()
        
        # Условие: в каждой строке ровно 4 целых числа
        if len(tokens) != 4:
            sys.exit(f"line {i+1}: expected 4 tokens, got {len(tokens)}")
        
        try:
            h1, m1, h2, m2 = map(int, tokens)
        except ValueError:
            sys.exit(f"line {i+1}: non-integer token")
        
        # Условие: часы от 0 до 23, минуты от 0 до 59
        if not (0 <= h1 <= 23 and 0 <= h2 <= 23):
            sys.exit(f"line {i+1}: hour out of range [0,23]")
        if not (0 <= m1 <= 59 and 0 <= m2 <= 59):
            sys.exit(f"line {i+1}: minute out of range [0,59]")
        
        # Условие: если время открытия совпадает с временем закрытия — круглосуточно
        # (это не запрещено, просто описано; не требует проверки, т.к. допустимо)
        # Условие: если время открытия > времени закрытия — работа через полночь
        # (это тоже просто описание, не ошибка)
    
    # Все проверки пройдены — валидный ввод
    return

validate()
