def merge(x, y):
    k = x
    p = y
    if (a - y) % 2 == 1:
        p1 = a - x
    else:
        p1 = (y - x) * 2
    merged = [0] * p1
    i = 0
    while x != p and y != (k + p1):
        if s1[x] > s1[y]:
            merged[i] = s1[y]
            y += 1
        else:
            merged[i] = s1[x]
            x += 1
        i += 1
    if x == p:
        while y != (k + p1):
            merged[i] = s1[y]
            y += 1
            i += 1
    elif y == (k + p1):
        while x != p:
            merged[i] = s1[x]
            x += 1
            i += 1
    i = 0
    for j in range(k, k + p1):
        s1[j] = merged[i]
        i += 1
    return k


def merge_sort(m, n):
    if n == 0:
        return
    if (n - m) == 1:
        return m
    if (n - m) == 3:
        return merge(merge_sort(m, (n - m) // 2 + m + 1),
                     merge_sort((n - m) // 2 + m + 1, n))
    return merge(merge_sort(m, (n - m) // 2 + m),
                 merge_sort((n - m) // 2 + m, n))


a = int(input())
s1 = list(map(int, input().split()))
merge_sort(0, a)
print(*s1)