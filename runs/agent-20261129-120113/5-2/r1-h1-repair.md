```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    class RNG:
        def __init__(self, s):
            self.state = s
        def __call__(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    rng = RNG(seed)
    
    t = 1
    n = 200000
    x = 1
    a = [x] * n
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 4 * 1024 * 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```