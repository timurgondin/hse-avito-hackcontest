```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1000
    k = 10
    
    # Build n filenames: all 'a'*1999 + last char varying
    # Use deterministic pattern based on seed for last char
    files = []
    base = 'a' * 1999
    for i in range(n):
        # last char: deterministic but varied
        c = chr(ord('a') + (i + seed) % 26)
        files.append(base + c)
    
    # Build sequence: all distinct to maximize transitions
    # Use arithmetic progression mod n to avoid repeats
    a = []
    start = 1
    step = 7
    for i in range(k):
        idx = (start + i * step) % n
        a.append(idx + 1)  # 1-indexed
    
    # Build input
    data = []
    data.append(str(n))
    data.extend(files)
    data.append(str(k))
    data.append(' '.join(map(str, a)))
    
    result = '\n'.join(data) + '\n'
    assert len(result.encode()) <= 256 * 1024 * 1024  # 256 MiB
    print(result, end='')

if __name__ == '__main__':
    main()
```