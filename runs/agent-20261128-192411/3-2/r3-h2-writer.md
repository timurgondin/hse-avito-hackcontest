```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    n = 1000
    k = 2
    a = [1, n]
    
    # Build files: s[0] = "aa", s[1] = "aaa", s[2] = "aaab", ..., s[999] = "aaax"
    # Use deterministic pattern based on index to ensure construction holds
    files = []
    base = "aa"
    for i in range(n):
        suffix = chr(ord('a') + (i % 26))
        if i < 26:
            files.append(base + suffix)
        else:
            files.append(base + suffix + str(i // 26))
    
    # Ensure first file is "aa" and last file is "aaax" (or similar)
    files[0] = "aa"
    files[-1] = "aaax"
    
    # Build data string
    data = []
    data.append(str(n))
    data.extend(files)
    data.append(str(k))
    data.append(" ".join(map(str, a)))
    
    result = "\n".join(data)
    assert len(result.encode()) <= 256 * 1024 * 1024
    print(result)

if __name__ == "__main__":
    main()
```