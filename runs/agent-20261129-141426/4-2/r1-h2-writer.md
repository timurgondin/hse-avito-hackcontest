```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем два блока, которые вместе покрывают WxL при одинаковых z-границах
    # Но при неправильной сортировке (по z, без упорядочения start before end) может быть WA
    
    # Размеры арены
    W = random.randint(8, 10)
    L = random.randint(8, 10)
    
    # Высота слоя покрытия
    z_low = random.randint(0, 2)
    z_high = z_low + random.randint(1, 3)
    
    # Делим прямоугольник по X на две части
    split_x = random.randint(1, W - 1)
    
    # Блок 1: левая часть
    x1_1 = 0
    x2_1 = split_x
    y1_1 = 0
    y2_1 = L
    z1_1 = z_low
    z2_1 = z_high
    
    # Блок 2: правая часть
    x1_2 = split_x
    x2_2 = W
    y1_2 = 0
    y2_2 = L
    z1_2 = z_low
    z2_2 = z_high
    
    # Генерируем вход: N=2, W, L, затем два блока
    n = 2
    lines = [f"{n} {W} {L}"]
    lines.append(f"{x1_1} {y1_1} {z1_1} {x2_1} {y2_1} {z2_1}")
    lines.append(f"{x1_2} {y1_2} {z1_2} {x2_2} {y2_2} {z2_2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```