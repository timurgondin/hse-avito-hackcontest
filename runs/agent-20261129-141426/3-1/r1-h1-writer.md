```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем тест для гипотезы: пустое дерево (n=0)
    # По условию при n=0 нужно выводить "YES"
    # Неправильное решение может вывести "NO" из-за проверки цвета корня до обработки n=0
    
    n = 0
    print(n)

if __name__ == "__main__":
    main()
```