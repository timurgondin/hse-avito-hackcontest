import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем N от 1 до 1000 (но для маленьких тестов — чаще малые N)
    # С вероятностью 0.3 — N=1, 0.2 — N=2, 0.2 — N=3, иначе равномерно 1..1000
    r = random.random()
    if r < 0.3:
        n = 1
    elif r < 0.5:
        n = 2
    elif r < 0.7:
        n = 3
    else:
        n = random.randint(1, min(1000, max(1, random.randint(1, 1000))))
    
    lines = [str(n)]
    
    for _ in range(n):
        # Генерируем два интервала: [h1, m1] — [h2, m2]
        # Возможные особые случаи:
        # - круглосуточно: h1==h2 and m1==m2
        # - пересекает полночь: h1*60+m1 > h2*60+m2
        # - обычный интервал
        
        # Выбираем тип интервала
        interval_type = random.choice(['normal', 'overnight', '24h'])
        
        if interval_type == '24h':
            # Круглосуточно: например, 0 0 0 0 или 12 0 12 0
            h1 = random.randint(0, 23)
            m1 = random.randint(0, 59)
            h2, m2 = h1, m1
        elif interval_type == 'overnight':
            # Начало — вечер/ночь, конец — утро следующего дня
            # h1 в [18,23], h2 в [0,6]
            h1 = random.randint(18, 23)
            m1 = random.choice([0, 15, 30, 45])
            h2 = random.randint(0, 6)
            m2 = random.choice([0, 15, 30, 45])
            # Убедимся, что h1*60+m1 > h2*60+m2 (в минутах суток)
            t1 = h1 * 60 + m1
            t2 = h2 * 60 + m2
            if t1 <= t2:
                # Если случайно не так — просто поменяем местами или перегенерим
                # Но по условию допустимо и такое — просто интерпретируется как overnight
                # Так что оставим как есть — условие допускает.
                pass
        else:  # normal
            # Обычный интервал: h1 <= h2, и если h1 == h2, то m1 <= m2
            h1 = random.randint(0, 23)
            m1 = random.randint(0, 59)
            # h2 >= h1, и если h2 == h1, то m2 >= m1
            if h1 == 23:
                h2 = 23
                m2 = random.randint(m1, 59)
            else:
                h2 = random.randint(h1, 23)
                if h2 == h1:
                    m2 = random.randint(m1, 59)
                else:
                    m2 = random.randint(0, 59)
        
        lines.append(f"{h1} {m1} {h2} {m2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
