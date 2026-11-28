def check(inp: str, out: str, ref: str) -> bool:
    """
    Проверяет, является ли out корректной турнирной таблицей для входа inp.
    ref не используется, но оставлен для совместимости.
    """
    try:
        lines_in = inp.strip().split('\n')
        K = int(lines_in[0].strip())
        points = list(map(int, lines_in[1].strip().split()))
        
        lines_out = out.strip().split('\n')
        if len(lines_out) != K:
            return False
        
        table = []
        for i, line in enumerate(lines_out):
            nums = line.strip().split()
            if len(nums) != K:
                return False
            row = []
            for j, s in enumerate(nums):
                try:
                    val = int(s)
                except:
                    return False
                if val not in (0, 1, 2):
                    return False
                row.append(val)
            # Главная диагональ — нули
            if row[i] != 0:
                return False
            table.append(row)
        
        # Проверка симметрии: a[i][j] + a[j][i] должно быть 2 (для i != j)
        for i in range(K):
            for j in range(i + 1, K):
                if table[i][j] + table[j][i] != 2:
                    return False
        
        # Проверка сумм очков
        computed_points = [sum(row) for row in table]
        # Упорядочим computed_points по убыванию и сравним с points (которые уже упорядочены по убыванию)
        computed_points_sorted = sorted(computed_points, reverse=True)
        if computed_points_sorted != points:
            return False
        
        return True
    except:
        return False
