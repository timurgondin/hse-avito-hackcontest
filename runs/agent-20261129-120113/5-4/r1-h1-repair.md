```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    state = seed
    def rand():
        nonlocal state
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        return state
    
    t = 1
    n = 200000
    a = [1] * n
    
    data = f"{t}\n{n}\n" + " ".join(map(str, a)) + "\n"
    assert len(data.encode()) <= 4 * 1024 * 1024  # well under any realistic limit
    print(data, end='')

if __name__ == "__main__":
    main()
```