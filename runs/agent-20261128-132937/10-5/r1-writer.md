### Генератор 1
```python
import random, sys
random.seed(int(sys.argv[1]))

n = 1
x0 = random.randint(-10000, 10000)
y0 = random.randint(-10000, 10000)
x1 = x0
y1 = y0

print(n, x0, y0)
print(x1, y1)
```

### Генератор 2
```python
import random, sys
random.seed(int(sys.argv[1]))

# Генерируем негоризонтальное ребро и точку на нём
x1 = random.randint(-10000, 10000)
y1 = random.randint(-10000, 10000)
dx = random.randint(1, 20000)  # чтобы x2 != x1
dy = random.randint(1, 20000)  # чтобы y2 != y1
x2 = x1 + dx
y2 = y1 + dy

# Точка на отрезке: параметр t = 0.5 (середина), но используем целые
# (x0, y0) = ((x1+x2)//2, (y1+y2)//2) — может быть нецелым, поэтому возьмём t = k/2, k=1
x0 = x1 + dx // 2
y0 = y1 + dy // 2

# Убедимся, что точка лежит на отрезке: (x0 - x1)*(y2 - y1) == (x2 - x1)*(y0 - y1)
# и min(x1,x2) <= x0 <= max(x1,x2), аналогично для y
# При чётных dx,dy это гарантировано; при нечётных — проверим и подправим
if (dx % 2 == 1) or (dy % 2 == 1):
    # Если dx или dy нечётны, то x0 или y0 могут быть нецелыми в средней точке,
    # но мы используем целочисленное деление, поэтому точка может не лежать строго на отрезке.
    # Поэтому возьмём t = 1/2 в рациональных координатах, но выразим через целые:
    # x0 = x1 + dx, y0 = y1 + dy — это конец отрезка, не подходит.
    # Лучше: возьмём x0 = x1 + dx//2, y0 = y1 + dy//2, и если dx или dy нечётны,
    # то точка может не лежать на прямой. Поэтому сделаем dx и dy чётными.
    dx = dx + (dx % 2)
    dy = dy + (dy % 2)
    x2 = x1 + dx
    y2 = y1 + dy
    x0 = x1 + dx // 2
    y0 = y1 + dy // 2

# Убедимся, что координаты в пределах
if abs(x0) > 10000 or abs(y0) > 10000 or abs(x2) > 10000 or abs(y2) > 10000:
    # Если вышли за границы — откатим к меньшим значениям
    scale = 10000 // max(abs(x2), abs(y2), 1)
    x1 = random.randint(-1000, 1000)
    y1 = random.randint(-1000, 1000)
    dx = random.randint(2, 1000) * 2  # чётное
    dy = random.randint(2, 1000) * 2  # чётное
    x2 = x1 + dx
    y2 = y1 + dy
    x0 = x1 + dx // 2
    y0 = y1 + dy // 2

# Проверим границы
assert abs(x0) <= 10000 and abs(y0) <= 10000
assert abs(x1) <= 10000 and abs(y1) <= 10000
assert abs(x2) <= 10000 and abs(y2) <= 10000

# Минимум 3 вершины (треугольник), чтобы многоугольник был корректным
n = 3
print(n, x0, y0)
print(x1, y1)
print(x2, y2)
# Третья вершина — любая, не коллинеарная
x3 = x1 + random.randint(-1000, 1000)
y3 = y1 + random.randint(-1000, 1000)
print(x3, y3)
```

### Генератор 3
```python
import random, sys
random.seed(int(sys.argv[1]))

# Генерируем многоугольник, где точка совпадает с вершиной, но не с первой
n = random.randint(3, 10)
x0 = random.randint(-1000, 1000)
y0 = random.randint(-1000, 1000)

# Вершины: сначала точка, потом другие, чтобы точка была не первой
vertices = []
for i in range(n):
    if i == 0:
        # Пропускаем, чтобы точка не была первой
        continue
    if i == 1:
        vertices.append((x0, y0))
    else:
        x = random.randint(-1000, 1000)
        y = random.randint(-1000, 1000)
        vertices.append((x, y))

# Добавим первую вершину — любую, не совпадающую с (x0,y0), чтобы избежать вырождения
x_first = x0 + random.randint(1, 10)
y_first = y0 + random.randint(1, 10)
vertices.insert(0, (x_first, y_first))

# Убедимся, что все координаты в пределах
for i, (x, y) in enumerate(vertices):
    if abs(x) > 10000 or abs(y) > 10000:
        # Перегенерируем
        vertices = []
        for j in range(n):
            if j == 1:
                vertices.append((x0, y0))
            else:
                x = random.randint(-10000, 10000)
                y = random.randint(-10000, 10000)
                vertices.append((x, y))
        vertices[0] = (x0 + random.randint(1, 10), y0 + random.randint(1, 10))
        break

# Проверим, что точка совпадает с одной из вершин, но не с первой
assert (x0, y0) in vertices[1:], "Точка не совпадает ни с одной вершиной, кроме первой"

print(n, x0, y0)
for x, y in vertices:
    print(x, y)
```