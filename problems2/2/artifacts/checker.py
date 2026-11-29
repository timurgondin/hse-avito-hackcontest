import math

def check(inp: str, out: str, ref: str) -> bool:
    try:
        inp_lines = inp.strip().splitlines()
        out_lines = out.strip().splitlines()
        ref_lines = ref.strip().splitlines()
        
        # Вход: первая строка — N
        N = int(inp_lines[0])
        points = []
        for i in range(1, N + 1):
            x, y = map(int, inp_lines[i].split())
            points.append((x, y))
        
        # Выход: первая строка — R, вторая — раскраска (N чисел)
        if len(out_lines) < 2:
            return False
        
        try:
            R = float(out_lines[0])
        except ValueError:
            return False
        
        try:
            colors = list(map(int, out_lines[1].split()))
        except ValueError:
            return False
        
        if len(colors) != N:
            return False
        
        for c in colors:
            if c not in (1, 2):
                return False
        
        # Проверка: для каждой пары вышек одной частоты расстояние >= 2R - 2e-6
        eps = 2e-6
        for i in range(N):
            for j in range(i + 1, N):
                if colors[i] == colors[j]:
                    dx = points[i][0] - points[j][0]
                    dy = points[i][1] - points[j][1]
                    d = math.hypot(dx, dy)
                    if d < 2 * R - eps - 1e-12:  # небольшой запас для float
                        return False
        
        # Проверка оптимальности: R не меньше, чем в ref (если ref оптимален)
        try:
            ref_R = float(ref_lines[0])
        except (ValueError, IndexError):
            # Если ref невалиден — считаем, что ref не оптимален, но out может быть оптимален
            # Однако по условию ref — правильное решение, так что ref_R должен быть числом
            return False
        
        # R в out должно быть не меньше, чем ref_R (с допуском на погрешность)
        # Но: ref_R — оптимальное значение, и out.R должно быть в [ref_R - 1e-6, ref_R + 1e-6]
        # Однако: если out.R > ref_R + 1e-6, то либо ref не оптимален, либо out неверен.
        # Но по условию ref — правильный вывод, значит ref_R — оптимальное R*.
        # Поэтому out.R должно быть ≥ R* - 1e-6, иначе неоптимально.
        # Однако: условие требует **максимальную** мощность, и проверка раскраски допускает R, чуть меньше R*.
        # Но: если out.R < R* - 1e-6, то это неоптимально (можно увеличить R).
        # Поэтому: out.R должно быть ≥ R* - 1e-6.
        if R < ref_R - 1e-6 - 1e-12:
            return False
        
        return True
    except Exception:
        return False
