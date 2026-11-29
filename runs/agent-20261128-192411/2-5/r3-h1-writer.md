```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: A = k, B = 1, where 2 ≤ k ≤ 10^9
    # Генерируем случайное A в диапазоне [2, 10^9], B = 1
    A = random.randint(2, 10**9)
    B = 1
    
    data = f"{A}\n{B}\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```