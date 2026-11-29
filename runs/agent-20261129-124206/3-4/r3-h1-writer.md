```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    root = 1
    
    # Build right chain: i has right child i+1, left = null
    # Keys strictly increasing: key[i] = i
    # All colors black: 'B'
    lines = []
    lines.append(f"{n} {root}")
    
    for i in range(1, n + 1):
        left = "null" if i == n else str(i + 1)
        right = "null"
        key = i
        color = "B"
        lines.append(f"{i} {key} {left} {right} {color}")
    
    data = "\n".join(lines) + "\n"
    assert len(data.encode()) <= 2 * 1024 * 1024  # 2 MiB limit
    print(data, end="")

if __name__ == "__main__":
    main()
```