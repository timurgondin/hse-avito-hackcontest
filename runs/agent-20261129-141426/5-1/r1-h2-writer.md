```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 4
    # construction: массив с двумя равными максимальными элементами, например [3, 5, 2, 5]
    # генерируем случайный массив длины 4 с двумя равными максимумами
    max_val = random.randint(3, 7)
    other_vals = [random.randint(0, max_val) for _ in range(2)]
    arr = [other_vals[0], max_val, other_vals[1], max_val]
    
    data = f"{t}\n{n}\n"
    data += " ".join(map(str, arr)) + "\n"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```