```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: root key=3 (B), right son key=5 (B), 
    # right son's left son key=4 (R), all other subtrees are NIL
    n = 3
    root = 1
    
    # Vertex 1: root, key=3, left=null, right=2, color=B
    # Vertex 2: key=5, left=3, right=null, color=B
    # Vertex 3: key=4, left=null, right=null, color=R
    
    data = f"{n}\n{root}\n"
    data += "1 3 null 2 B\n"
    data += "2 5 3 null B\n"
    data += "3 4 null null R\n"
    
    # Ensure size constraint (no explicit limit given, but keep it minimal)
    assert len(data.encode()) <= 1024
    
    print(data, end='')

if __name__ == "__main__":
    main()
```