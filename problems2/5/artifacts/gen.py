import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    random.seed(int(sys.argv[1]))

    # Генерируем один тест
    t = random.randint(1, 10)

    out_lines = [str(t)]

    # Ограничим суммарную длину массивов для маленьких тестов
    max_total_n = 200
    remaining = max_total_n

    for _ in range(t):
        # Гарантируем n >= 2 и n <= remaining
        n_min = 2
        n_max = max(n_min, remaining - (t - _ - 1) * n_min)  # оставляем по 2 на каждый оставшийся тест
        if n_max < n_min:
            n_max = n_min
        n = random.randint(n_min, n_max)
        remaining -= n

        out_lines.append(str(n))

        # Генерируем массив
        if random.random() < 0.15:
            # Все элементы равны
            x = random.randint(0, (1 << 18) - 1)
            arr = [x] * n
        elif random.random() < 0.15:
            # Монотонный массив
            start = random.randint(0, (1 << 17))
            step = random.choice([-1, 1]) * random.randint(1, 100)
            arr = [start + i * step for i in range(n)]
            arr = [max(0, min((1 << 18) - 1, x)) for x in arr]
        elif random.random() < 0.15:
            # Много нулей
            arr = [0 if random.random() < 0.5 else random.randint(1, (1 << 18) - 1) for _ in range(n)]
        else:
            arr = [random.randint(0, (1 << 18) - 1) for _ in range(n)]

        out_lines.append(' '.join(map(str, arr)))

    print('\n'.join(out_lines))

if __name__ == "__main__":
    main()
