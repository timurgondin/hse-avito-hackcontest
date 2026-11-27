import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем случайный тест, но с учетом граничных и специальных случаев
    # С вероятностью 0.15 — граничный случай (N=1, M=1, или M=10000, или массы/стоимости=100)
    # С вероятностью 0.1 — особый случай из примеров (например, N=1, M=597, m1=18, c1=16)
    # С вероятностью 0.1 — N=2, как в примере 2
    # Остальное — случайные в рамках ограничений
    
    r = random.random()
    
    if r < 0.05:
        # Минимальный: N=1, M=1, m1=1, c1=1
        N = 1
        M = 1
        masses = [1]
        costs = [1]
    elif r < 0.10:
        # Максимальные значения: N=100, M=10000, все массы=100, все стоимости=100
        N = 100
        M = 10000
        masses = [100] * N
        costs = [100] * N
    elif r < 0.15:
        # Пример 1: N=1, M=597, m1=18, c1=16
        N = 1
        M = 597
        masses = [18]
        costs = [16]
    elif r < 0.20:
        # Пример 2: N=2, M=789, m=[45,44], c=[51,41]
        N = 2
        M = 789
        masses = [45, 44]
        costs = [51, 41]
    elif r < 0.25:
        # Все предметы слишком тяжелые: M=0 (но M должно быть ≥1 по условию!) → не допустимо.
        # Вместо этого: M=1, все массы=2 → ответ 0
        N = random.randint(1, 10)
        M = 1
        masses = [random.randint(2, 100) for _ in range(N)]
        costs = [random.randint(1, 100) for _ in range(N)]
    elif r < 0.30:
        # Все предметы можно взять: сумма масс ≤ M
        N = random.randint(1, 10)
        masses = [random.randint(1, 100) for _ in range(N)]
        total_mass = sum(masses)
        M = random.randint(total_mass, min(10000, total_mass + 1000))
        costs = [random.randint(1, 100) for _ in range(N)]
    elif r < 0.35:
        # Равные массы и стоимости (например, все одинаковые)
        N = random.randint(1, 10)
        m_val = random.randint(1, 100)
        c_val = random.randint(1, 100)
        masses = [m_val] * N
        costs = [c_val] * N
        M = random.randint(1, 10000)
    elif r < 0.40:
        # Много предметов с одинаковой массой, разной стоимостью
        N = random.randint(5, 10)
        m_val = random.randint(1, 100)
        masses = [m_val] * N
        costs = list(range(1, N+1))  # 1..N
        random.shuffle(costs)
        M = random.randint(1, 10000)
    elif r < 0.45:
        # Маленькие N, но M=10000 (максимум), чтобы проверить полный перебор
        N = random.randint(1, 5)
        masses = [random.randint(1, 100) for _ in range(N)]
        costs = [random.randint(1, 100) for _ in range(N)]
        M = 10000
    else:
        # Случайный тест в рамках ограничений
        N = random.randint(1, 100)
        masses = [random.randint(1, 100) for _ in range(N)]
        costs = [random.randint(1, 100) for _ in range(N)]
        M = random.randint(1, 10000)
    
    # Вывод
    print(N, M)
    print(" ".join(map(str, masses)))
    print(" ".join(map(str, costs)))

if __name__ == '__main__':
    main()
