import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем M: от 1 до 10^9, иногда на границах
    if random.random() < 0.1:
        M = 1
    elif random.random() < 0.2:
        M = 10**9
    else:
        M = random.randint(1, 10**9)
    
    # Генерируем a_0..a_30: от 1 до 10^9
    a = []
    for i in range(31):
        if random.random() < 0.15:
            # Небольшие значения (до 100)
            val = random.randint(1, 100)
        elif random.random() < 0.25:
            # Значения на границе
            val = random.choice([1, 10**9])
        else:
            # Ограничиваем до 10^9
            val = random.randint(1, 10**9)
        a.append(val)
    
    # Иногда делаем все a_i = 1 (как в примере)
    if random.random() < 0.1:
        a = [1] * 31
    
    # Иногда делаем a_i = min(2^i, 10^9) — исправлено!
    if random.random() < 0.1:
        a = [min(2**i, 10**9) for i in range(31)]
    
    # Иногда делаем очень дешевую первую карточку (a0 маленькая, остальные большие)
    if random.random() < 0.1:
        a = [1] + [10**9] * 30
    
    # Иногда делаем M = 1 (минимальный случай)
    if random.random() < 0.1:
        M = 1
    
    # Иногда делаем M = сумме всех карточек (граничный случай)
    if random.random() < 0.1:
        total = sum(a)
        M = total
    
    # Вывод
    print(M)
    print(" ".join(map(str, a)))

if __name__ == "__main__":
    main()
