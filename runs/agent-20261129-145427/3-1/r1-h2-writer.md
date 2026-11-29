```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем тест, где корень красный (нарушает свойство 3)
    n = 1
    root = 1
    key = random.randint(1, 100)
    color = 'R'
    
    # Формируем выходные данные в точном формате
    lines = []
    lines.append(f"{n} {root}")
    lines.append(f"{root} {key} null null {color}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```