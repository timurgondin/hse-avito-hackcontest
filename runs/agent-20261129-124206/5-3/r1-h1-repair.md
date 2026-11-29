```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    def next_int():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        return seed

    t = 1
    n = 200000
    a = [1] * n  # Construction: all elements equal to 1 (triggers TLE in buggy solution)

    data = f"{t}\n{n}\n" + " ".join(map(str, a)) + "\n"
    assert len(data.encode()) <= 400009
    print(data, end='')

if __name__ == "__main__":
    main()
```