```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 4
    # construction: [3, 5, 2, 5] — отрезок [2,3] (элементы 5,2) имеет интересность 5,
    # но неправильное решение вычисляет 0 вместо 5
    a = [3, 5, 2, 5]
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```