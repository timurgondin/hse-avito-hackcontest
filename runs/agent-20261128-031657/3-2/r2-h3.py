import random, sys, time

random.seed(int(sys.argv[1]))

def gen():
    # Генерируем крайние случаи: n=1, k=1, файлы длиной 0 или 1, повторы
    n = random.choice([1, 2])
    files = []
    for _ in range(n):
        if random.random() < 0.5:
            s = ""  # пустая строка — допустима по условию? Нет: "строчных латинских букв", длина >=1? Условие: "длина не превосходит 2000", но не сказано, что >=1. Однако "строчных латинских букв" подразумевает хотя бы одну букву? Но в условии: "состоят только из строчных латинских букв" — значит, пустая строка запрещена.
            # Поэтому генерируем длину от 1 до 3
            length = random.randint(1, 3)
            s = ''.join(random.choices('abc', k=length))
        else:
            length = random.randint(1, 3)
            s = ''.join(random.choices('abc', k=length))
        files.append(s)
    while len(set(files)) != n:
        files = []
        for _ in range(n):
            length = random.randint(1, 3)
            s = ''.join(random.choices('abc', k=length))
            files.append(s)
    k = random.choice([1, 2])
    query = [random.randint(1, n) for _ in range(k)]
    return n, files, k, query

def print_test(n, files, k, query):
    print(n)
    for s in files:
        print(s)
    print(k)
    print(' '.join(map(str, query)))

# Проверка на RE: симулируем неправильное решение, которое делает:
#   - обращение к files[query[i] - 1] без проверки, что query[i] >= 1 и < n+1
#   - или при n=1 и k=1 обращение к query[0] и query[-1] (если индексация с 1 и используется query[i-1] при i=1)
# Мы просто генерируем тесты, где:
#   - n=1, k=1, query=[1] — стандартный кейс, но неправильное решение может попытаться сравнить query[0] и query[-1] (если в цикле `for i in range(1, m+1)` и `query[i-1]`, то при i=1: query[0], а при i=0: query[-1] — это 1, но если массив query длины m+1 и query[0] не инициализирован — RE)
#   - или n=1