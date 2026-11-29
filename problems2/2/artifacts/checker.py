import math

def check(inp: str, out: str, ref: str) -> bool:
    # Parse input
    lines = inp.strip().splitlines()
    n = int(lines[0])
    points = []
    for i in range(1, n + 1):
        x, y = map(int, lines[i].split())
        points.append((x, y))
    
    # Parse output: first line R, second line colors
    out_lines = out.strip().splitlines()
    if len(out_lines) < 2:
        return False
    try:
        R = float(out_lines[0])
    except:
        return False
    try:
        colors = list(map(int, out_lines[1].split()))
    except:
        return False
    
    if len(colors) != n:
        return False
    if any(c not in (1, 2) for c in colors):
        return False
    
    # Parse ref: first line R_ref, second line colors_ref
    ref_lines = ref.strip().splitlines()
    if len(ref_lines) < 2:
        return False
    try:
        R_ref = float(ref_lines[0])
    except:
        return False
    try:
        colors_ref = list(map(int, ref_lines[1].split()))
    except:
        return False
    
    if len(colors_ref) != n:
        return False
    if any(c not in (1, 2) for c in colors_ref):
        return False
    
    # Check R is optimal: |R - R_ref| <= 1e-6 (within tolerance)
    if abs(R - R_ref) > 1e-6:
        return False
    
    # Check coloring validity for output: for each color group, all pairwise distances >= 2R - 2e-6
    eps = 2e-6
    for c in (1, 2):
        group = [i for i in range(n) if colors[i] == c]
        for i in range(len(group)):
            for j in range(i + 1, len(group)):
                d = math.sqrt((points[group[i]][0] - points[group[j]][0])**2 +
                              (points[group[i]][1] - points[group[j]][1])**2)
                if d < 2 * R - eps:
                    return False
    
    return True
