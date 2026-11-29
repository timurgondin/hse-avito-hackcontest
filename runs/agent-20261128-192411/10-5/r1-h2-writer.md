```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем вырожденный многоугольник: все вершины на одной горизонтальной прямой y = c
    # Точка лежит на этом отрезке, но не совпадает с вершинами
    c = random.randint(-1000, 1000)
    
    # Минимум 3 вершины для многоугольника
    n = random.randint(3, 90000)
    
    # Генерируем x-координаты так, чтобы они образовывали отрезок
    # Делаем их строго возрастающими для простоты
    x_coords = sorted(random.randint(-1000, 1000) for _ in range(n))
    
    # Убедимся, что есть как минимум 2 разных x-координаты (иначе все точки совпадут)
    if x_coords[0] == x_coords[-1]:
        x_coords[-1] += random.choice([-1, 1])
        x_coords.sort()
    
    # Точка будет лежать на отрезке между первой и последней вершиной, но не совпадать с ними
    # Берем середину между первой и последней x-координатой, округляем к целому
    mid_x = (x_coords[0] + x_coords[-1]) // 2
    # Убедимся, что mid_x не совпадает ни с одной вершиной
    while mid_x in x_coords:
        mid_x += 1
    
    # Координаты точки: (mid_x, c)
    px, py = mid_x, c
    
    # Формируем выходные данные
    lines = [f"{n} {px} {py}"]
    for i in range(n):
        lines.append(f"{x_coords[i]} {c}")
    
    data = "\n".join(lines) + "\n"
    
    # Проверка размера (в байтах)
    assert len(data.encode()) <= 256 * 1024 * 1024, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```