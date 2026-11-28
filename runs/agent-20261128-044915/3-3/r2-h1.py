import random, sys

random.seed(int(sys.argv[1]))

# Гипотеза 1: существует файл, имя которого является префиксом текущего файла,
# и оптимальный переход — через Alt-поиск с длиной префикса < длины имени текущего файла

# Генерируем n=3 файла, где один файл — префикс другого
# Пример: ["ab", "a", "c"] — переход от "ab" к "a" через Alt+"" (но это не разрешено, т.к. Alt+"" не перемещает),
# но Alt+"" не сработает, зато Alt+"a" сработает и переместит на "a", если "a" — префикс "ab"

# Построим: файлы в порядке: ["abc", "ab", "d"]
# Тогда от "abc" к "ab":
#   - down: abc -> ab (1 нажатие)
#   - Alt+"a": abc -> ab (длина префикса 1, стоимость 1+1=2)
#   - Alt+"ab": abc -> ab (длина 2, стоимость 1+2=3)
#   Но оптимально — down (1 нажатие)
# Нам нужно, чтобы Alt-переход был выгоднее, чем down.

# Идея: пусть файл "ab" находится далеко по списку от "abc", но близко по префиксу.
# Например, порядок файлов: ["abc", "d", "e", "ab"]
# Тогда:
#   - down: abc -> d -> e -> ab (3 нажатия)
#   - Alt+"a": abc -> ab (стоимость 1 (Alt) + 1 (символ 'a') = 2)
# Это выгоднее.

# Проверим: файлы должны быть в таком порядке, чтобы "ab" шёл после "abc", но не соседом.

# Генерируем:
n = random.choice([3, 4, 5])
# Гарантируем, что есть два файла, один из которых — префикс другого
# Выбираем длину префикса p >= 1, и два имени: base и base + extra
base_len = random.randint(2, 5)
extra_len = random.randint(1, 3)
p = random.randint(1, base_len - 1)  # длина префикса, по которому будем искать

base = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=base_len))
extra = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=extra_len))
prefix = base[:p]

# Создаём список имён, где base + extra и base (но base уже есть как base, а нам нужно base + extra и base)
# Но base уже есть, а base + extra — отдельный файл.
# Пусть файлы: [base + extra, ... , base]
# Чтобы Alt+prefix сработал на base, и это был ближайший файл вниз.

# Построим список:
files = [base + extra]
# Добавим (n-2) случайных файлов, не начинающихся с prefix и не совпадающих
used = {base + extra, base}
while len(files) < n - 1:
    s = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=random.randint(1, 6)))
    if s not in used and not s.startswith(prefix):
        files.append(s)
        used.add(s)

# Добавим base в конец
files.append(base)

# Перемешаем промежуточные файлы, но base должен быть в конце, base+extra — в начале
# Чтобы от base+extra к base было выгодно Alt+prefix
random.shuffle(files[1:-1])

# Убедимся, что base не совпадает ни с каким другим именем
assert len(set(files)) == n

# Порядок редактирования:
# Сначала на base+extra (файл 0), потом на base (файл n-1)
# Но курсор стартует с файла 0 (base+extra), и нужно перейти к base (индекс n-1)
# Вход: k=2, a1=1 (base+extra), a2=n (base)
# Но нумерация файлов с 1, и файлы в порядке: files[0], files[1], ..., files[n-1]
# Файл base+extra — номер 1, base — номер n

# Генерируем последовательность: [1, n]
k = 2
a = [1, n]

# Вывод
print(n)
for f in files:
    print(f)
print(k)
print(*a)
