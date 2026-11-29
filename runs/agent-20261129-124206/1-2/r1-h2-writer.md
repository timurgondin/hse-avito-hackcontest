```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA on n=1: single element array
    n = 1
    # Element can be any in range [-10^9, 10^9], pick random
    a = [random.randint(-10**9, 10**9)]
    
    data = f"{n}\n{' '.join(map(str, a))}"
    print(data)

if __name__ == "__main__":
    main()
```