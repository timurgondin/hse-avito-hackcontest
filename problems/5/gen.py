import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем N: от 1 до 1000, но для маленьких тестов — чаще малые N
    # С вероятностью 0.3 — N=1, 0.2 — N=2, 0.2 — N=3, иначе равномерно 1..1000 (но ограничим до 10 для маленьких тестов)
    r = random.random()
    if r < 0.3:
        N = 1
    elif r < 0.5:
        N = 2
    elif r < 0.7:
        N = 3
    else:
        N = random.randint(1, min(1000, 10))  # маленькие N для генерации
    
    # Генерируем N интервалов
    intervals = []
    for _ in range(N):
        # С вероятностью 0.2 — круглосуточная касса (открытие == закрытие)
        if random.random() < 0.2:
            h = random.randint(0, 23)
            m = random.randint(0, 59)
            h1 = h2 = h
            m1 = m2 = m
        else:
            # Генерируем два случайных момента времени (в минутах от 00:00)
            t1 = random.randint(0, 24 * 60 - 1)
            t2 = random.randint(0, 24 * 60 - 1)
            
            # С вероятностью 0.3 — интервал, пересекающий полночь (t1 > t2)
            if random.random() < 0.3:
                if t1 == t2:
                    t2 = (t1 + 1) % (24 * 60)
                if t1 <= t2:
                    t1, t2 = t2, t1  # теперь t1 > t2
            else:
                # Нормальный интервал (t1 <= t2), но не круглосуточный
                if t1 == t2:
                    t2 = (t1 + 1) % (24 * 60)
                if t1 > t2:
                    t1, t2 = t2, t1
            
            h1, m1 = divmod(t1, 60)
            h2, m2 = divmod(t2, 60)
        
        intervals.append((h1, m1, h2, m2))
    
    # Выводим тест
    print(N)
    for (h1, m1, h2, m2) in intervals:
        print(f"{h1} {m1} {h2} {m2}")

if __name__ == "__main__":
    main()
