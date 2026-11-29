```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем вырожденный многоугольник: все вершины на прямой y = c
    # Точка лежит на этой прямой, но между вершинами (не совпадает с вершинами)
    # При этом p.y == c, но алгоритм не распознает точку на ребре
    
    # Выбираем c (y-координату прямой)
    c = random.randint(-1000, 1000)
    
    # Генерируем x-координаты вершин, чтобы они образовывали отрезок
    # Минимум 3 вершины, как требуется в construction
    n = random.randint(3, 90000)
    
    # Генерируем x-координаты, чтобы они образовывали отрезок с длиной >= 2
    x_min = random.randint(-9000, 8000)
    x_max = x_min + random.randint(2, 2000)
    
    # Создаем вершины на прямой y=c, включая концы отрезка и точки внутри
    vertices = []
    # Добавляем концы отрезка
    vertices.append((x_min, c))
    vertices.append((x_max, c))
    
    # Добавляем точки между ними
    for _ in range(n - 2):
        x = random.randint(x_min + 1, x_max - 1)
        vertices.append((x, c))
    
    # Сортируем по x для правильного обхода (все на одной прямой)
    vertices.sort()
    
    # Генерируем точку на прямой y=c, но не совпадающую с вершинами
    # Выбираем x между двумя соседними вершинами
    for i in range(len(vertices) - 1):
        if vertices[i+1][0] - vertices[i][0] > 1:
            px = random.randint(vertices[i][0] + 1, vertices[i+1][0] - 1)
            py = c
            break
    else:
        # Если все вершины совпадают, берем другую точку
        px = vertices[0][0] + 1
        py = c
    
    # Формируем выходные данные
    data_lines = [f"{n} {px} {py}"]
    for x, y in vertices:
        data_lines.append(f"{x} {y}")
    
    data = "\n".join(data_lines) + "\n"
    
    # Проверка размера (если есть лимит, но в условии не указан)
    # В данном случае просто выводим
    print(data, end='')

if __name__ == "__main__":
    main()
```