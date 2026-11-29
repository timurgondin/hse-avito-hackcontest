```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Гипотеза: WA из-за проверки только суммы площадей проекций без проверки пересечения по Z
    # construction: два блока с одинаковыми XY-проекциями, покрывающими всё основание (W*L),
    # но их Z-интервалы не пересекаются. Один блок сам по себе покрывает всё основание по XY,
    # но не покрывает ни одной высоты целиком. Правильный ответ — NO, но WA-решение ответит YES с 1 блоком.
    
    # Возьмем W = L = 100 (в пределах ограничений)
    W, L = 100, 100
    N = 2
    
    # Блок 1: z1 = [0, 50), блок 2: z2 = [50, 100)
    # Оба покрывают всё основание: x1=0, y1=0, x2=W, y2=L
    x1, y1, z1_low = 0, 0, 0
    x2, y2, z1_high = W, L, 50
    
    x3, y3, z2_low = 0, 0, 50
    x4, y4, z2_high = W, L, 100
    
    # Генерируем данные
    data_lines = []
    data_lines.append(f"{N} {W} {L}")
    data_lines.append(f"{x1} {y1} {z1_low} {x2} {y2} {z1_high}")
    data_lines.append(f"{x3} {y3} {z2_low} {x4} {y4} {z2_high}")
    
    data = "\n".join(data_lines) + "\n"
    
    # Проверка размера (в байтах)
    assert len(data.encode('utf-8')) <= 1024 * 1024  # 1 МБ — безопасный лимит
    
    print(data, end='')

if __name__ == '__main__':
    main()
```