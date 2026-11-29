```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    n = 0
    data = str(n) + "\n"
    
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```