import sys

def validate():
    data = sys.stdin.read()
    lines = data.splitlines()
    
    # Проверка: ровно 3 строки во входе (возможен перевод строки в конце)
    if len(lines) < 3:
        sys.exit("недостаточно строк")
    if len(lines) > 3 and (len(lines) == 4 and lines[-1] == ''):
        pass  # допустим лишний перевод в конце
    elif len(lines) > 3:
        sys.exit("слишком много строк")
    
    # Строка 1: N и M
    line1 = lines[0].split()
    if len(line1) != 2:
        sys.exit("в первой строке должно быть два числа")
    
    # Проверка: натуральное число N, не превышающее 100
    try:
        N = int(line1[0])
    except ValueError:
        sys.exit("N не является целым числом")
    if N <= 0 or N > 100:
        sys.exit("N должно быть натуральным и не превышать 100")
    
    # Проверка: натуральное число M, не превышающее 10000
    try:
        M = int(line1[1])
    except ValueError:
        sys.exit("M не является целым числом")
    if M <= 0 or M > 10000:
        sys.exit("M должно быть натуральным и не превышать 10000")
    
    # Строка 2: N масс m_i
    line2 = lines[1].split()
    if len(line2) != N:
        sys.exit("вторая строка должна содержать ровно N чисел")
    
    masses = []
    for i, s in enumerate(line2):
        try:
            m_i = int(s)
        except ValueError:
            sys.exit(f"элемент m_{i+1} не является целым числом")
        # Проверка: m_i — натуральное, не превышает 100
        if m_i <= 0 or m_i > 100:
            sys.exit(f"m_{i+1} должно быть натуральным и не превышать 100")
        masses.append(m_i)
    
    # Строка 3: N стоимостей c_i
    line3 = lines[2].split()
    if len(line3) != N:
        sys.exit("третья строка должна содержать ровно N чисел")
    
    costs = []
    for i, s in enumerate(line3):
        try:
            c_i = int(s)
        except ValueError:
            sys.exit(f"элемент c_{i+1} не является целым числом")
        # Проверка: c_i — натуральное, не превышает 100
        if c_i <= 0 or c_i > 100:
            sys.exit(f"c_{i+1} должно быть натуральным и не превышать 100")
        costs.append(c_i)
    
    # Все проверки пройдены
    return

validate()
