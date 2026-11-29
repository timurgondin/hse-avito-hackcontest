import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем N: от 0 до 8 (маленькие тесты), иногда до 30
    if random.random() < 0.7:
        n = random.randint(0, 8)
    else:
        n = random.randint(0, 30)
    
    # Генерируем массив
    if n == 0:
        arr = []
    else:
        # Смесь: малые числа, граничные, повторы
        choices = []
        # Малые числа: -5..5
        choices.extend(range(-5, 6))
        # Граничные: -10^9, -10^9+1, 10^9-1, 10^9
        choices.extend([-10**9, -10**9+1, 10**9-1, 10**9])
        # Иногда добавляем 0, 1, -1 явно (уже входят, но подчеркнем)
        arr = [random.choice(choices) for _ in range(n)]
    
    # Вывод
    print(n)
    if n > 0:
        print(" ".join(map(str, arr)))
    # Если n == 0, вторую строку не печатаем — валидатор примет

if __name__ == "__main__":
    main()
