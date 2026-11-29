def mergeSort(a, n):
    if n == 1 or n == 0:
        return a
    else:
        mid = n // 2
        a1 = mergeSort(a[:mid], mid)
        a2 = mergeSort(a[mid:], n - mid)
        mer = [0] * n
        ix = 0
        jx = 0
        for i in range(n):
            if ix == n // 2:
                mer[jx + ix:] = a2[jx:]
                break
            elif jx == n - n // 2:
                mer[ix + jx:] = a1[ix:]
                break
            if a1[ix] <= a2[jx]:
                mer[i] = a[ix]
                ix += 1
            elif a2[jx] < a1[ix]:
                mer[i] = a2[jx]
                jx += 1
        return mer


n = int(input())
a = list(map(int, input().split()))
print(*mergeSort(a, n))