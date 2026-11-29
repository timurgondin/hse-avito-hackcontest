n = int(input())
a = list(map(int, input().split()))
c = [0] * n


def merge(b1, e1, b2, e2, ind):
    if e1 - b1 > 1 or e2 - b2 > 1:
        merge(b1, b1 + max(1, (e1 - b1) // 2), b1 + max(1, (e1 - b1)) // 2, e1,
              ind)
        merge(b2, b2 + max(1, (e2 - b2) // 2), b2 + max(1, (e2 - b2)) // 2, e2,
              b2)
        for i in range(e2 - b1):
            if b2 >= e2:
                a[ind + i] = c[b1]
                b1 += 1
            elif b1 >= e1:
                a[ind + i] = c[b2]
                b2 += 1
            elif c[b1] < c[b2]:
                a[ind + i] = c[b1]
                b1 += 1
            else:
                a[ind + i] = c[b2]
                b2 += 1
    else:
        for i in range(e2 - b1):
            if b2 >= e2:
                c[ind + i] = a[b1]
                b1 += 1
            elif b1 >= e1:
                c[ind + i] = a[b2]
                b2 += 1
            elif a[b1] < a[b2]:
                c[ind + i] = a[b1]
                b1 += 1
            else:
                c[ind + i] = a[b2]
                b2 += 1


merge(0, n // 2, n // 2, n, 0)
print(*a)