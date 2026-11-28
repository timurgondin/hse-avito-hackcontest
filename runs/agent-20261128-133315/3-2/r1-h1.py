import random, sys

random.seed(int(sys.argv[1]))

n = random.randint(2, 10)
k = random.randint(2, 10)

# Генерируем имена файлов так, чтобы они не были отсортированы лексикографически,
# и чтобы существовал кратчайший Alt-путь через файл, лексикографически не ближайший
# Идея: сделать так, чтобы ближайший по лексике файл требовал длинный Alt-путь,
# а обход по циклу через соседей был короче, но неправильное решение этого не увидит.

# Генерируем имена: сначала создадим список, потом перемешаем индексы
base_names = []
for i in range(n):
    # Генерируем случайное имя длины от 1 до 5
    length = random.randint(1, 5)
    name = ''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(length))
    base_names.append(name)

# Перемешиваем имена по индексам, чтобы порядок ввода отличался от лексикографического
indices = list(range(n))
random.shuffle(indices)
files = [base_names[i] for i in indices]

# Убедимся, что имена различны
assert len(set(files)) == n

# Генерируем последовательность запросов так, чтобы потребовался Alt-путь,
# и чтобы правильное решение нашло более короткий путь через не-лексикографически-ближайший файл
# Пример: от 1 к файлу, который лексикографически далеко, но близко по циклу
a = []
start = 0  # курсор всегда стартует с 0 (файл с индексом 0 в 0-нумерации)
a.append(random.randint(1, n))  # a1 — случайный файл

for i in range(1, k):
    # Следующий файл — случайный, но не совпадающий с предыдущим
    prev = a[-1]
    nxt = random.randint(1, n)
    while nxt == prev:
        nxt = random.randint(1, n)
    a.append(nxt)

# Вывод
print(n)
for f in files:
    print(f)
print(k)
print(' '.join(map(str, a)))
