import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем N: от 1 до 1000, с акцентом на малые и граничные значения
    r = random.random()
    if r < 0.3:
        N = random.randint(1, 10)
    elif r < 0.6:
        N = random.randint(11, 100)
    else:
        N = random.randint(101, 1000)
    
    # Генерируем имена файлов: уникальные, строчные латинские, длина <= 2000
    filenames = []
    used = set()
    
    for i in range(N):
        while True:
            # Длина имени: от 1 до min(2000, 100), редко до 500
            if random.random() < 0.8:
                length = random.randint(1, 5)
            else:
                length = random.randint(1, min(500, 2000))
            name = ''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(length))
            if name not in used:
                used.add(name)
                filenames.append(name)
                break
    
    # Генерируем k: от 1 до 10
    k = random.randint(1, 10)
    
    # Генерируем последовательность a_i: от 1 до N, с возможными повторами
    if random.random() < 0.4:
        a = [random.randint(1, N)] * k
    else:
        a = [random.randint(1, N) for _ in range(k)]
    
    # Выводим тест
    print(N)
    for name in filenames:
        print(name)
    print(k)
    print(' '.join(map(str, a)))

if __name__ == "__main__":
    main()
