import sys

def main():
    data = sys.stdin.read().splitlines()
    
    # Проверка количества строк: ровно 2 (допустимы лишние пробелы и пустые строки в конце, но не в начале/середине)
    if len(data) < 1:
        sys.exit("empty input")
    if len(data) > 2:
        sys.exit("more than 2 lines")
    
    # Первая строка: число N
    if not data[0].strip():
        sys.exit("first line is empty")
    try:
        n = int(data[0].strip())
    except ValueError:
        sys.exit("first line is not an integer")
    
    # Проверка диапазона N: 0 <= N <= 10^6
    if not (0 <= n <= 10**6):
        sys.exit("N out of range [0, 10^6]")
    
    # Вторая строка: N целых чисел
    if len(data) == 1:
        # Если вторая строка отсутствует, то N должно быть 0
        if n != 0:
            sys.exit("N > 0 but second line missing")
        # Если n == 0, то вторая строка может отсутствовать — допустимо
        return
    
    # data[1] должна существовать и содержать ровно N чисел
    line = data[1].strip()
    if not line and n > 0:
        sys.exit("second line empty but N > 0")
    
    tokens = line.split()
    if len(tokens) != n:
        sys.exit(f"expected {n} numbers, got {len(tokens)}")
    
    # Проверка каждого числа: целое, в диапазоне [-10^9, 10^9]
    for i, tok in enumerate(tokens):
        try:
            x = int(tok)
        except ValueError:
            sys.exit(f"token {i} is not an integer")
        if not (-10**9 <= x <= 10**9):
            sys.exit(f"number {i} out of range [-10^9, 10^9]")

if __name__ == "__main__":
    main()
