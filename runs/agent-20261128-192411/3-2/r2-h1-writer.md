```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1000
    k = 10
    filenames = ['a' * 2000] * n
    a = [1] * k
    for i in range(1, k):
        a[i] = (a[i-1] + 1) % n + 1
    
    data = f"{n}\n"
    for name in filenames:
        data += f"{name}\n"
    data += f"{k}\n"
    data += " ".join(map(str, a)) + "\n"
    
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```