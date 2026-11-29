def Merge_two_list(lst1, lst2):
    i = j = 0
    ans = []
    while i < len(lst1) and j < len(lst2):
        if lst1[i] < lst2[j]:
            ans.append(lst1[i])
            i += 1
        else:
            ans.append(lst2[j])
            j += 1
    while i < len(lst1):
        ans.append(lst1[i])
        i += 1
    while j < len(lst2):
        ans.append(lst2[j])
        j += 1
    return ans


def Sort(lst):
    if len(lst) == 1:
        return lst
    else:
        mid = len(lst) // 2
        left = lst[:mid]
        right = lst[mid:]
        return Merge_two_list(Sort(left), Sort(right))


n = int(input())
if n == 0:
    print(0)
else:
    lst = list(map(int, input().split()))
    print(*Sort(lst))