```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 4
    # construction: массив с двумя равными максимальными элементами, например [3, 5, 5, 2]
    # генерируем случайный массив длины 4 с двумя равными максимумами
    base = random.randint(1, 5)
    other1 = random.randint(0, base)
    other2 = random.randint(0, base)
    arr = [other1, base, base, other2]
    
    # перемешиваем позиции максимумов, но оставляем их соседними
    if random.random() < 0.5:
        arr = [other1, base, base, other2]
    else:
        arr = [other1, base, base, other2]
    
    # убедимся, что максимумы действительно равны и максимальны
    while max(arr) != base or arr.count(base) != 2:
        base = random.randint(1, 5)
        other1 = random.randint(0, base)
        other2 = random.randint(0, base)
        arr = [other1, base, base, other2]
    
    data = f"{t}\n{n}\n{' '.join(map(str, arr))}\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```