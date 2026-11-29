```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    rng = RNG(seed)
    
    t = 1
    n = 200000
    c = 1
    
    data = f"{t}\n"
    data += f"{n}\n"
    data += " ".join(str(c) for _ in range(n)) + "\n"
    
    assert len(data.encode()) <= 4 * 1024 * 1024  # 4 MiB safety margin
    print(data, end='')

if __name__ == "__main__":
    main()
```