import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    random.seed(int(sys.argv[1]))
    
    # Генерируем один тест
    t = random.randint(1, 5)  # малое число тестов
    
    print(t)
    total_n = 0
    max_total_n = 200000  # не превышаем лимит, но для малых тестов берем << 2e5
    
    for _ in range(t):
        # Генерируем n: от 2 до min(30, remaining)
        remaining = max_total_n - total_n
        n = random.randint(2, min(30, remaining))
        total_n += n
        
        print(n)
        
        # Генерируем массив
        # С вероятностью 0.5 — нетривиальный случай (максимум достигается)
        if random.random() < 0.5:
            # Строим нетривиальный отрезок: например, [x, y] где x & m != 0 и XOR не 0
            # Пример: [1, 7] -> m=7, (1&7)=1, (7&7)=7, 1^7=6
            base = random.randint(1, (1 << 18) - 1)
            # Сделаем отрезок длины 2: [base, base | ((1<<k)-1)] для малого k
            k = random.randint(1, 6)
            mask = (1 << k) - 1
            a = base & mask
            b = base | mask
            arr = [a, b]
            # Добавим случайные элементы в начало/конец, чтобы n > 2
            for _ in range(n - 2):
                arr.append(random.randint(0, (1 << 18) - 1))
            random.shuffle(arr)
        else:
            # Случайный массив с малыми числами (часто 0,1,2,3,7)
            arr = [random.choice([0, 1, 2, 3, 7, 15]) for _ in range(n)]
        
        # Убедимся, что n элементов
        while len(arr) < n:
            arr.append(random.randint(0, (1 << 18) - 1))
        arr = arr[:n]
        
        print(" ".join(map(str, arr)))

if __name__ == "__main__":
    main()
