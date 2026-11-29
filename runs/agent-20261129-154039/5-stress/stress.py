import sys
import random

def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python gen.py <seed>")
    random.seed(int(sys.argv[1]))

    # Генерируем один тест (не набор из t тестов, а один набор входных данных)
    # Согласно ТЗ: "напечатай ОДИН тест", и "Запуск: python gen.py <seed>; ... напечатай ОДИН тест."
    # Т.е. один набор: сначала t, потом t наборов.

    # Генерируем t от 1 до 10 (маленький, чтобы тесты были "маленькими")
    t = random.choice([1, 2, 3])
    print(t)

    total_n = 0
    max_total_n = 200  # маленький, чтобы тесты были быстрыми; <= 2e5 в сумме
    for _ in range(t):
        # n от 2 до min(20, 2e5 - total_n), чтобы сумма не превышала 200
        max_n_here = max(2, min(20, max_total_n - total_n))
        if max_n_here < 2:
            n = 2
        else:
            n = random.randint(2, max_n_here)
        total_n += n

        print(n)
        # Элементы: 0 <= a_i < 2^18, но для маленьких тестов можно брать до 2^10
        # Делаем разнообразие: иногда большие числа, иногда маленькие
        if random.random() < 0.3:
            # маленькие числа (до 100)
            arr = [random.randint(0, 100) for _ in range(n)]
        elif random.random() < 0.6:
            # средние (до 2^10)
            arr = [random.randint(0, 1023) for _ in range(n)]
        else:
            # большие (до 2^18 - 1)
            arr = [random.randint(0, (1 << 18) - 1) for _ in range(n)]

        # Иногда добавляем особые случаи:
        if random.random() < 0.2:
            # все элементы равны
            x = random.randint(0, 100)
            arr = [x] * n
        elif random.random() < 0.2:
            # много нулей
            arr = [0 if random.random() < 0.5 else random.randint(1, 100) for _ in range(n)]
        elif random.random() < 0.2:
            # строго возрастающая
            start = random.randint(0, 50)
            arr = [start + i for i in range(n)]
        elif random.random() < 0.2:
            # строго убывающая
            start = random.randint(50, 100)
            arr = [start - i for i in range(n)]

        # Ограничиваем до диапазона
        arr = [min(x, (1 << 18) - 1) for x in arr]
        arr = [max(x, 0) for x in arr]

        print(" ".join(map(str, arr)))

if __name__ == "__main__":
    main()