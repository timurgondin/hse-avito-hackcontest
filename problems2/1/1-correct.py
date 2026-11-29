n = int(input())
if n != 0:
    arr = list(map(int, input().split()))
    arr.sort()
    print(*arr)