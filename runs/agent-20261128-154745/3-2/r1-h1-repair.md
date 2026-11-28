```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    n = 1000
    k = 10
    
    # Generate n distinct filenames of length ~2000
    filenames = []
    for i in range(n):
        # Each filename: prefix + unique suffix to ensure distinctness
        prefix = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=1990))
        suffix = f"{i:04d}"
        filenames.append(prefix + suffix)
    
    # Generate sequence of k file indices (1-indexed)
    seq = [random.randint(1, n) for _ in range(k)]
    
    # Output
    print(n)
    for name in filenames:
        print(name)
    print(k)
    print(' '.join(map(str, seq)))

if __name__ == '__main__':
    main()
```