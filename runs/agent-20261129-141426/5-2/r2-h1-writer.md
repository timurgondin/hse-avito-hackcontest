```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 3
    # construction: [x, M, x] where M > x > 0
    # choose M=3, x=1 as in the example
    a = [1, 3, 1]
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```