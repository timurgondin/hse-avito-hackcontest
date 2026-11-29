```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1000
    k = 10
    file_name = 'a' * 2000
    filenames = [file_name] * n
    a = [1] * k
    for i in range(1, k):
        a[i] = (a[i-1] + 1) % n + 1
    
    data = f"{n}\n"
    data += "\n".join(filenames) + "\n"
    data += f"{k}\n"
    data += " ".join(map(str, a)) + "\n"
    
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```