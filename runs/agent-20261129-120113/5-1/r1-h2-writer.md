```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: create array where max element is not the global max
    # but local max gives higher interest than global max would
    # Example: [7, 5] -> interest = (7&7)^(5&7) = 7^5 = 2
    # But code might compute incorrectly as 0 due to wrong order of operations
    
    # Build test case: t=1, n=2, a=[7,5]
    # This should give answer 2, but buggy code might output 0
    
    t = 1
    n = 2
    a = [7, 5]
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```