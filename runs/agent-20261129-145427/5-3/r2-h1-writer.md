```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем тест по гипотезе: массив из 3+ равных положительных элементов
    # Длина от 3 до 8 (маленькая), значение от 1 до 10 (малое)
    n = random.randint(3, 8)
    val = random.randint(1, 10)
    arr = [val] * n
    
    # Формируем вывод в точном формате: t=1, n, массив
    print(1)
    print(n)
    print(' '.join(map(str, arr)))

if __name__ == "__main__":
    main()
```