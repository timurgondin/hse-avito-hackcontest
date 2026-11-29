def merge_(test_1, test_2):
    ind_1 = 0
    ind_2 = 0
    arr = []
    while ind_1 < len(test_1) and ind_2 < len(test_2):
        if test_1[ind_1] <= test_2[ind_2]:
            arr.append(test_1[ind_1])
            ind_1 += 1
        else:
            arr.append(test_2[ind_2])
            ind_2 += 1
    if ind_1 <= len(test_1) - 1:
        arr.extend(test_1[ind_1:])
    if ind_2 <= len(test_2) - 1:
        arr.extend(test_2[ind_2:])
    return arr


def sort_(test_1, test_2):
    if len(test_1) < 2:
        if len(test_2) == 2 and test_2[0] > test_2[1]:
            test_2[0], test_2[1] = test_2[1], test_2[0]
        return merge_(test_1, test_2)
    return merge_(sort_(test_1[:len(test_1) // 2], test_1[len(test_2) // 2:]),
                  sort_(test_2[:len(test_2) // 2], test_2[len(test_2) // 2:]))


n = int(input())
test_1 = [int(i) for i in input().split()]
if n > 1:
    print(' '.join(list(map(str, sort_(test_1[:len(test_1) // 2],
                                       test_1[len(test_1) // 2:])))))
elif n == 1:
    print(test_1[0])