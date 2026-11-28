Вот генераторы для каждой гипотезы:

---

### Генератор 1 (TLE: построение графа требует O(n²) операций при n=1000)

```python
import random, sys

random.seed(int(sys.argv[1]))

n = 1000
k = 10

# Генерируем имена файлов — лексикографически отсортированные, чтобы усилить худший случай
# (в неправильном решении slice_max вызывается для всех пар, и при отсортированных строках
# prefixes[j][i] будут большими, но slice_max всё равно перебирает диапазон)
files = []
base = "a" * 2000  # максимально возможная длина
for i in range(n):
    # Генерируем строки, близкие к лексикографически отсортированным:
    # добавляем по одному 'b' в начало, остальное — 'a'
    files.append("b" * i + "a" * (2000 - i))

# Генерируем запросы — случайные, но фиксируем, чтобы k=10
query = [1] + [random.randint(1, n) for _ in range(k)]

print(n)
for f in files:
    print(f)
print(k)
print(" ".join(map(str, query)))
```

---

### Генератор 2 (logic/WA: файлы не отсортированы лексикографически — нарушается предположение о LCP)

```python
import random, sys

random.seed(int(sys.argv[1]))

n = random.randint(2, 1000)
k = random.randint(1, 10)

# Генерируем имена файлов в случайном порядке (не лексикографически!)
# Чтобы нарушить логику неправильного решения, которое полагается на сортировку
files = []
for _ in range(n):
    length = random.randint(1, 2000)
    s = ''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(length))
    files.append(s)

# Генерируем запросы
query = [1] + [random.randint(1, n) for _ in range(k)]

print(n)
for f in files:
    print(f)
print(k)
print(" ".join(map(str, query)))
```

---

### Генератор 3 (re/RE: Alt-переход с весом = длина строки + 2, но длина строки = 0 или 2000)

```python
import random, sys

random.seed(int(sys.argv[1]))

n = random.randint(2, 1000)
k = random.randint(1, 10)

# Генерируем имена файлов: один файл пустой (длина 0), остальные — максимально длинные
# Это может вызвать RE при вычислении d[i][j] = max_prefix + 2, если max_prefix = 0,
# и при попытке вывести Alt + 0 символов (но в коде выводится `d[pr[v]][v] - 1` символов,
# и если d=2, то выводится 1 символ — OK, но если d=MAXL (бесконечность), то может быть ошибка)
# Однако более надёжный триггер — когда файлы имеют длину 2000, и max_prefix = 2000,
# тогда d[j][i] = 2000 + 2 = 2002, и при попытке вывести 2001 символ через Alt-последовательность
# может быть превышен лимит вывода (но в условии не указан лимит на вывод, только CPU/память).
# Поэтому используем крайний случай: n=1, k=1, файл пустой — тогда при Alt-переходе
# (если он будет) будет попытка вывести Alt + 0 символов, но в коде `cout_slice(files[route[j] - 1], g.distance_[route[j]] - g.distance_[route[j - 1]] - 1)`
# и если разность весов = 2, то выводится 1 символ — OK.
# Лучше: n=1, но тогда граф не содержит рёбер Alt (т.к. j > i не выполняется), и Alt-переход не строится.
# Поэтому используем n=2, файлы одинаковые (длина 2000), тогда LCP=2000, и d[0][1] = 2000+2=2002.

# Генерируем два одинаковых длинных файла
files = ["a" * 2000, "a" * 2000]
for i in range(2, n):
    length = random.randint(1, 2000)
    s = ''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(length))
    files.append(s)

query = [1] + [random.randint(1, n) for _ in range(k)]

print(n)
for f in files:
    print(f)
print(k)
print(" ".join(map(str, query)))
```