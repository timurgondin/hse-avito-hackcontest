```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем дерево из 2 вершин, где левый сын корня - null (0), правый - вершина с меньшим ключом (нарушение BST)
    n = 2
    root = 1
    
    # Вершина 1: корень, ключ=5, левый=0 (null), правый=2, цвет=B
    # Вершина 2: ключ=3 (меньше корня, но в правом поддереве - нарушение BST)
    v1_key = 5
    v2_key = 3
    
    lines = [f"{n} {root}"]
    lines.append(f"1 {v1_key} 0 2 B")
    lines.append(f"2 {v2_key} 0 0 B")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```