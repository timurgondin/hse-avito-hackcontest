import sys
import random

def generate_test(seed):
    random.seed(seed)
    
    # Генерируем K от 1 до 100 (но для маленьких тестов — лучше до 10)
    # Для разнообразия: иногда маленькие, иногда большие, иногда граничные
    if random.random() < 0.3:
        K = random.randint(1, 4)  # очень маленькие
    elif random.random() < 0.6:
        K = random.randint(5, 10)
    else:
        K = random.randint(11, 100)
    
    # Генерируем валидную последовательность очков
    # Способ: сначала генерируем произвольный турнир, потом считаем очки
    # Это гарантирует, что ответ существует.
    
    # Создаём матрицу результатов: a[i][j] — очки команды i против j (i != j), a[i][i] = 0
    # Для каждой пары (i, j), i < j: выбираем исход — (2,0), (0,2) или (1,1)
    # С вероятностями: 0.4 — победа i, 0.4 — победа j, 0.2 — ничья (чтобы были и ничьи)
    
    points = [0] * K
    # Для каждой пары (i, j), i < j:
    for i in range(K):
        for j in range(i + 1, K):
            r = random.random()
            if r < 0.4:
                # i победила j: i получает 2, j — 0
                points[i] += 2
                points[j] += 0
            elif r < 0.8:
                # j победила i
                points[i] += 0
                points[j] += 2
            else:
                # ничья
                points[i] += 1
                points[j] += 1
    
    # Теперь упорядочим points по убыванию (как в условии)
    points.sort(reverse=True)
    
    # Иногда (редко) вставим граничный случай: все равны
    if random.random() < 0.1 and K >= 1:
        # Для любого K: сумма = K*(K-1), значит среднее = K-1
        # Последовательность [K-1, K-1, ..., K-1] всегда реализуема (см. пример 2 для K=4)
        points = [K - 1] * K
    
    # Иногда (редко) сделаем "одна команда выиграла всё"
    if random.random() < 0.1:
        # Для K=1: [0]
        if K == 1:
            points = [0]
        else:
            # Команда 0 победила всех: 2*(K-1) очков
            # Остальные K-1 команд играют между собой: сумма их очков = (K-1)*(K-2)
            # Сгенерируем валидную последовательность для K-1 команд и добавим её
            sub_points = [0] * (K - 1)
            for i in range(K - 1):
                for j in range(i + 1, K - 1):
                    r = random.random()
                    if r < 0.4:
                        sub_points[i] += 2
                    elif r < 0.8:
                        sub_points[j] += 2
                    else:
                        sub_points[i] += 1
                        sub_points[j] += 1
            sub_points.sort(reverse=True)
            points = [2 * (K - 1)] + sub_points
    
    # Иногда (редко) сделаем "циклический" для нечётных K: каждая команда выигрывает у следующих (K-1)/2
    if random.random() < 0.1 and K % 2 == 1:
        # Для нечётного K: каждая команда выигрывает у (K-1)/2 команд и проигрывает (K-1)/2 — очков = (K-1)
        points = [K - 1] * K
    
    # Вывод
    print(K)
    print(" ".join(map(str, points)))

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    generate_test(int(sys.argv[1]))
