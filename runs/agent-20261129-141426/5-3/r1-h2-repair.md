```python
import sys

def main():
    seed = int(sys.argv[1])
    # Генератор для TLE-сценария: массив из одинаковых элементов > 0
    # Согласно гипотезе, это вызывает O(n^2) поведение в неправильном решении
    # При этом вход должен соответствовать ограничениям задачи
    
    # Для одного набора данных
    n = 200000
    a_val = 1  # любое положительное число < 2^18
    
    # Формируем вход
    t = 1
    data = []
    data.append(str(t))
    data.append(str(n))
    data.append(' '.join([str(a_val)] * n))
    
    result = '\n'.join(data)
    assert len(result.encode()) <= 256 * 1024 * 1024  # не превышает лимит памяти
    print(result)

if __name__ == '__main__':
    main()
```