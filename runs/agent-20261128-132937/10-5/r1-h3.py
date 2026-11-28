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
