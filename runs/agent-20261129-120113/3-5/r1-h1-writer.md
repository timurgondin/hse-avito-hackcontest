```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: tree with red root (n=1, root=1, vertex: 1 10 null null R)
    # This tests the hypothesis about nullptr dereference when root is red
    n = 1
    root = 1
    key = 10
    left = "null"
    right = "null"
    color = "R"
    
    data = f"{n}\n{root}\n{root} {key} {left} {right} {color}\n"
    assert len(data.encode()) <= 1024  # well under any realistic limit
    print(data, end='')

if __name__ == "__main__":
    main()
```