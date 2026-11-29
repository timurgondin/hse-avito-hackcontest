```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 4
    # construction: массив [3, 5, 2, 5] из гипотезы
    a = [3, 5, 2, 5]
    
    # случайные вариации с тем же паттерном (два равных максимума с элементами между ними)
    if seed % 3 == 0:
        a = [3, 5, 2, 5]
    elif seed % 3 == 1:
        a = [1, 7, 3, 7]
    else:
        a = [4, 6, 1, 6]
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```