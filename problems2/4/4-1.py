n, w, l = map(int,input().split())
lst_begin = []
ans = []
lst_end = []
lst = []
begins = []
summ = 0
for i in range(n):
    x1, y1, z1, x2, y2, z2 = map(int,input().split())
    lst_begin.append([z1,z2,(x2-x1)*(y2-y1)])
    lst_end.append([z2,z1,(x2-x1)*(y2-y1)])
    lst.append([z1,z2])
    summ+=(x2-x1)*(y2-y1)
    begins.append(z1+0.5)
    begins.append(z2-0.5)
pref_begin = [0 for i in range(n)]
pref_end = [0 for i in range(n)]
lst_begin.sort()
lst_end.sort()
for i in range(n):
    if i == 0:
        pref_end[0] = lst_end[0][2]
    else:
        pref_end[i] = pref_end[i-1] + lst_end[i][2]
for i in range(n-1,-1,-1):
    if i == n-1:
        pref_begin[i] = lst_begin[i][2]
    else:
        pref_begin[i] = pref_begin[i+1] + lst_begin[i][2]
b = True
for i in begins:
    l1, r1 = -1, n
    while r1 - l1>1:
        m = (l1+r1)//2
        if lst_begin[m][0]<i:
            l1 = m
        else:
            r1 = m
    l2,r2 = -1, n
    while r2-l2 > 1:
        m = (l2+r2)//2
        if lst_end[m][0]>i:
            r2 = m
        else:
            l2= m
    if l2!=-1:
        if r1!=n:
            if summ - pref_begin[r1]-pref_end[l2]==w*l and b:
                print('YES')
                for j in range(len(lst)):
                    if lst[j][0]<=i and i<=lst[j][1]:
                        ans.append(j+1)
                print(len(ans))
                for elem in ans:
                    print(elem, end = ' ')
                b = False
        else:
            if summ -pref_end[l2]==w*l and b:
                print('YES')
                for j in range(len(lst)):
                    if lst[j][0]<=i and i<=lst[j][1]:
                        ans.append(j+1)
                print(len(ans))
                for elem in ans:
                    print(elem, end = ' ')
                b = False
    else:
        if r1!=n:
            if summ -pref_begin[r1]==w*l and b:
                print('YES')
                for j in range(len(lst)):
                    if lst[j][0]<=i and i<=lst[j][1]:
                        ans.append(j+1)
                print(len(ans))
                for elem in ans:
                    print(elem, end = ' ')
                b = False
        else:
            if summ==w*l and b:
                print('YES')
                for j in range(len(lst)):
                    if lst[j][0]<=i and i<=lst[j][1]:
                        ans.append(j+1)
                print(len(ans))
                for elem in ans:
                    print(elem, end = ' ')
                b = False
if b:
    print('NO')