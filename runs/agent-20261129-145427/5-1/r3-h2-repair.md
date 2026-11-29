```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 200000
    a = list(range(n, 0, -1))
    t = 1
    out = [str(t)]
    out.append(str(n))
    out.append(' '.join(map(str, a)))
    print('\n'.join(out))

if __name__ == '__main__':
    main()
```