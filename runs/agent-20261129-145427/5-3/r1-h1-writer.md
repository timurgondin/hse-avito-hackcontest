```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем тест по гипотезе: массив с равными элементами > 0
    # Для n=3 и a=[5,5,5] правильный ответ 5, а неправильное решение может выдать 0
    
    # Случайный выбор параметров из семейства trigger
    n = random.randint(3, 8)  # маленький размер для эффективной проверки
    value = random.randint(1, 10)  # положительное значение
    a = [value] * n  # массив с равными элементами
    
    # Формируем вывод в точном формате
    t = 1
    output = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    sys.stdout.write(output)

if __name__ == "__main__":
    main()
```