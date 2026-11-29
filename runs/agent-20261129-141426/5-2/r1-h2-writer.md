```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем тест по гипотезе 2: массив с повторяющимся максимумом, где отрезок с максимумом внутри даёт большую интересность
    # construction: [1, 3, 1] — mx=3 в середине, отрезок [0,2] даёт (1&3)^(3&3)^(1&3)=1^3^1=3
    
    # Генерируем случайный массив длины 3..8 с повторяющимся максимумом
    n = random.randint(3, 8)
    mx = random.randint(1, (1 << 18) - 1)
    
    # Создаём массив, где максимум встречается как минимум дважды
    arr = [random.randint(0, mx) for _ in range(n)]
    
    # Убедимся, что максимум встречается минимум дважды
    if arr.count(mx) < 2:
        # Ставим максимум в случайные позиции
        positions = random.sample(range(n), 2)
        for i in positions:
            arr[i] = mx
        # Остальные элементы могут быть любыми <= mx
        for i in range(n):
            if i not in positions:
                arr[i] = random.randint(0, mx)
    
    # Убедимся, что n >= 2
    if n < 2:
        n = 2
        arr = [mx, mx]
    
    # Генерируем один тест
    t = 1
    print(t)
    print(n)
    print(" ".join(map(str, arr)))

if __name__ == "__main__":
    main()
```