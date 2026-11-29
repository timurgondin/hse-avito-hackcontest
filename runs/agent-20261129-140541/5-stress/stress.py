import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем один тест
    # Случайно выбираем t от 1 до 4 (маленький тест)
    t = random.randint(1, 4)
    
    # Случайно выбираем, будет ли тест "особый" (например, с ответом 0 или граничный)
    special_case = random.random() < 0.2
    
    lines = [str(t)]
    
    for _ in range(t):
        # Генерируем n: от 2 до 8 (маленький тест), иногда до 20
        if special_case and random.random() < 0.5:
            # Случайный особый случай: например, все нули
            n = random.randint(2, 8)
            a = [0] * n
        else:
            n = random.randint(2, 8)
            # Случайные числа в диапазоне [0, 2^18), но чаще маленькие
            if random.random() < 0.6:
                # Маленькие числа (до 10)
                a = [random.randint(0, 10) for _ in range(n)]
            else:
                # Включая большие числа, но не превышающие 2^18-1
                a = [random.randint(0, (1 << 18) - 1) for _ in range(n)]
        
        lines.append(str(n))
        lines.append(" ".join(map(str, a)))
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()