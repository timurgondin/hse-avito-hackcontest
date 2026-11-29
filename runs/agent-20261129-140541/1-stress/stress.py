import sys
import random

def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python gen.py <seed>")
    random.seed(int(sys.argv[1]))
    
    # Генерируем N: от 0 до 8 (маленький тест), иногда до 30
    if random.random() < 0.7:
        n = random.randint(0, 8)
    else:
        n = random.randint(0, 30)
    
    # Генерируем массив
    if n == 0:
        arr = []
    else:
        # Выбираем тип: малые числа, граничные, или смесь
        case = random.choice(['small', 'boundary', 'mixed'])
        
        if case == 'small':
            # Малые числа: от -10 до 10, часто повторы
            arr = [random.randint(-10, 10) for _ in range(n)]
        elif case == 'boundary':
            # Граничные значения: -10^9, -1, 0, 1, 10^9
            boundary_vals = [-10**9, -10**9 + 1, -1, 0, 1, 10**9 - 1, 10**9]
            arr = [random.choice(boundary_vals) for _ in range(n)]
        else:  # mixed
            # Смесь: малые и средние числа
            arr = [random.randint(-10**5, 10**5) for _ in range(n)]
    
    # Вывод
    print(n)
    if n > 0:
        print(" ".join(map(str, arr)))
    # Если n == 0, вторая строка не выводим — валидатор допустит и отсутствие

if __name__ == "__main__":
    main()