```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: tree with red root and n=1
    # According to hypothesis, some WA solution may crash on this case
    # due to dereferencing null parent pointer when checking parent of red node
    
    # But note: root must be black per RB tree property, so input with red root should be NO
    # The WA solution might skip root color check or mishandle parent of root
    
    # Let's construct n=1 with red root
    n = 1
    root = 1
    key = random.randint(1, 10**9)
    color = 'R'  # red root - violates property 3
    
    # Build input string
    data = f"{n}\n{root}\n{root} {key} null null {color}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 1024  # well under typical limits
    
    print(data, end='')

if __name__ == '__main__':
    main()
```