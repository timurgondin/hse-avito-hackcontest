import sys

def validate_input():
    data = sys.stdin.read()
    lines = data.strip().split('\n')
    
    # Проверка: ровно 2 строки (после strip — чтобы игнорировать пустые строки в конце)
    if len(lines) < 1:
        sys.exit("empty input")
    if len(lines) > 2:
        sys.exit("more than 2 lines in input")
    
    # Первая строка — K
    try:
        k_line = lines[0].strip()
        if not k_line:
            sys.exit("first line is empty")
        K = int(k_line)
    except ValueError:
        sys.exit("K is not an integer")
    
    # Проверка: K — натуральное число, не превосходящее 100
    if not (1 <= K <= 100):
        sys.exit("K must be natural and <= 100")
    
    # Вторая строка — K очков
    if len(lines) < 2:
        sys.exit("missing second line")
    
    points_str = lines[1].strip()
    if not points_str:
        sys.exit("second line is empty")
    
    try:
        points = list(map(int, points_str.split()))
    except ValueError:
        sys.exit("points are not integers")
    
    # Проверка: ровно K чисел
    if len(points) != K:
        sys.exit(f"expected {K} points, got {len(points)}")
    
    # Проверка: каждое число — неотрицательное целое, не превосходящее 2*(K-1)
    for i, p in enumerate(points):
        if not isinstance(p, int) or p < 0:
            sys.exit(f"point {i} is negative or not integer")
        if p > 2 * (K - 1):
            sys.exit(f"point {i} = {p} exceeds 2*(K-1) = {2*(K-1)}")
    
    # Проверка: неубывающий порядок? Нет — условие: "каждое следующее число не больше предыдущего"
    # То есть **невозрастающий** порядок: points[0] >= points[1] >= ... >= points[K-1]
    for i in range(1, K):
        if points[i] > points[i-1]:
            sys.exit(f"points are not non-increasing: points[{i}] > points[{i-1}]")
    
    # Гарантируется: "входные данные соответствуют реальному турниру, то есть хотя бы одна таблица, соответствующая входным данным, может быть построена"
    # Проверим это условие алгоритмически:
    # Необходимые и достаточные условия существования турнирной таблицы:
    # 1. Сумма всех очков = K*(K-1) — потому что каждый матч даёт ровно 2 очка (2+0 или 1+1), всего матчей C(K,2) = K*(K-1)/2, итого 2 * C(K,2) = K*(K-1)
    total = sum(points)
    expected_total = K * (K - 1)
    if total != expected_total:
        sys.exit(f"sum of points = {total} != {expected_total} = K*(K-1)")
    
    # 2. Условие Landau для турниров с весами (0,1,2 за игру, сумма за игру = 2)
    # Для любого m от 1 до K-1: sum_{i=0}^{m-1} d_i <= m*(m-1) + 2*m*(K - m)
    # где d_i — очки, отсортированные по убыванию
    points_sorted = sorted(points, reverse=True)
    for m in range(1, K):
        s = sum(points_sorted[:m])
        max_possible = m * (m - 1) + 2 * m * (K - m)
        if s > max_possible:
            sys.exit(f"Landau's inequality violated for m={m}: sum={s} > {max_possible}")
    
    # Если дошли сюда — всё OK
    return

if __name__ == "__main__":
    validate_input()
