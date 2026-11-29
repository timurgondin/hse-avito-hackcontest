```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: массив с одним большим элементом M близко к краю
    # Гипотеза: код может не учесть правильное XOR-составляющее из-за ошибки в формуле
    
    # Выбираем длину массива n >= 2
    n = random.randint(2, 200000)
    
    # Выбираем позицию максимума близко к краю (слева или справа)
    pos = random.choice([0, 1, n-2, n-1])
    
    # Выбираем значение максимума M (максимум 2^18 - 1)
    M = random.randint(1, (1 << 18) - 1)
    
    # Создаем массив
    a = [0] * n
    a[pos] = M
    
    # Заполняем остальные элементы нулями (или малыми значениями для надежности)
    for i in range(n):
        if i != pos:
            a[i] = 0
    
    # Формируем выходные данные
    t = 1
    data = f"{t}\n{n}\n"
    data += " ".join(map(str, a)) + "\n"
    
    # Проверка размера (в байтах)
    assert len(data.encode()) <= 2 * 1024 * 1024  # 2 MiB
    print(data, end='')

if __name__ == "__main__":
    main()
```