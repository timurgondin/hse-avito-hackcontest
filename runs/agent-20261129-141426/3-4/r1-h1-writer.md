```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем дерево, где нарушено свойство BST в поддереве, но проверка только по прямым детям не ловит
    # construction: n=3, root=1, корень имеет левого сына с большим ключом, но в поддереве этого сына есть ключ меньше корня
    # Пример: root=1 (key=5, B), left=2 (key=10, B), right=null; node2: left=3 (key=3, R), right=null
    # BST: 3 < 5, но 3 находится в левом поддереве 10, а 10 > 5 — нарушение (3 должно быть < 5)
    # Проверка по прямым детям: для узла 1: left=2, key=10 > 5 — нарушение, но в коде проверяется t->l->value >= t->value (10 >= 5 — true), и false не вернётся
    # Однако в условии задачи проверка BST требует строгого неравенства: left.key < node.key < right.key
    # Поэтому 10 > 5 — OK для левого сына? Нет: левый сын должен иметь key < root.key. 10 > 5 — нарушение BST.
    # Но в коде проверка: t->l->value >= t->value — 10 >= 5 — true, и false не вернётся. Это и есть баг.
    
    # Сделаем так, чтобы прямая проверка не сработала: левый сын должен иметь key < root.key, но в его поддереве есть key >= root.key
    # Пример: root=1 (key=5, B), left=2 (key=3, B), right=null; node2: left=null, right=3 (key=7, R)
    # BST: 7 > 5, но 7 в левом поддереве 5 — нарушение.
    # Проверка по прямым детям: для узла 1: left=2, key=3 < 5 — OK; для узла 2: right=3, key=7 > 2 — OK.
    # Но глобально: 7 > 5 и 7 в левом поддереве 5 — нарушение.
    
    n = 3
    root = 1
    nodes = [
        (1, 5, 2, 'null', 'B'),
        (2, 3, 'null', 3, 'B'),
        (3, 7, 'null', 'null', 'R')
    ]
    
    lines = [f"{n} {root}"]
    for num, key, left, right, color in nodes:
        lines.append(f"{num} {key} {left} {right} {color}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```