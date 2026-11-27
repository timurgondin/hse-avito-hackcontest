import sys

def validate():
    data = sys.stdin.read()
    lines = data.splitlines()
    
    # Проверка: ровно две строки (ввод состоит из двух чисел по одному на строку)
    if len(lines) != 2:
        sys.exit("expected exactly 2 lines")
    
    # Проверка: каждая строка содержит ровно одно целое число без лишних символов
    for i, line in enumerate(lines):
        stripped = line.strip()
        # Проверка: строка не пустая
        if not stripped:
            sys.exit(f"line {i+1} is empty")
        
        # Проверка: строка содержит только цифры (и, возможно, знак минус, но по условию числа натуральные — значит, без знака минус)
        # Уточнение: по условию "натуральные числа", значит, строго положительные целые числа, без знака минус
        if not stripped.isdigit():
            sys.exit(f"line {i+1} does not contain a natural number")
        
        # Проверка: число не слишком длинное (чтобы избежать переполнения при парсинге, хотя Python справляется, но для чистоты)
        if len(stripped) > 10:  # 10^9 имеет 10 цифр
            sys.exit(f"line {i+1} number is too large (more than 10^9)")
        
        # Парсим и проверяем диапазон
        try:
            num = int(stripped)
        except ValueError:
            sys.exit(f"line {i+1} is not a valid integer")
        
        # Проверка: "натуральные числа, 1 ≤ A, B ≤ 10^9"
        if num < 1 or num > 10**9:
            sys.exit(f"line {i+1} number must be in [1, 10^9], got {num}")
    
    # Дополнительно: проверка, что числа — целые и натуральные (уже проверено выше)
    # Условие не требует A ≠ B или что-то подобное, поэтому равные числа допустимы
    
    # Все проверки пройдены
    return

validate()
