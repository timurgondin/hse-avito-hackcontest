```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 200000
    a = [n - i for i in range(n)]
    
    print(t)
    print(n)
    print(' '.join(map(str, a)))

if __name__ == "__main__":
    main()
```