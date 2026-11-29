import sys

def validate():
    data = sys.stdin.read()
    # Проверка ограничения на размер входа (не более 1 МБ)
    if len(data.encode()) > 1024 * 1024:
        sys.exit("Input size exceeds 1 MB limit")
    
    lines = data.strip().splitlines()
    if not lines:
        sys.exit("Empty input")
    
    # Первая строка: либо "0", либо "N root"
    first_line = lines[0].split()
    if len(first_line) != 1 and len(first_line) != 2:
        sys.exit("First line must contain 1 or 2 integers")
    
    try:
        n = int(first_line[0])
    except ValueError:
        sys.exit("First token of first line must be integer N")
    
    if n < 0 or n > 100000:
        sys.exit("N must be in range [0, 10^5]")
    
    if n == 0:
        # Допустимый случай: только "0", больше ничего не должно быть
        if len(lines) != 1:
            sys.exit("For N=0, only one line is allowed")
        return  # Валидный вход
    
    # N > 0: первая строка должна содержать два числа
    if len(first_line) != 2:
        sys.exit("For N>0, first line must contain N and root")
    
    try:
        root = int(first_line[1])
    except ValueError:
        sys.exit("Second token of first line must be integer root")
    
    if root < 1 or root > n:
        sys.exit("Root must be in range [1, N]")
    
    # Проверка количества строк с описанием вершин
    if len(lines) != n + 1:
        sys.exit(f"Expected {n+1} lines, got {len(lines)}")
    
    # Словарь для проверки уникальности номеров вершин
    vertex_numbers = set()
    # Словарь для хранения информации о вершинах
    vertices = {}
    
    for i in range(1, n + 1):
        line = lines[i].strip()
        if not line:
            sys.exit(f"Line {i+1} is empty")
        
        parts = line.split()
        if len(parts) != 5:
            sys.exit(f"Line {i+1} must contain exactly 5 tokens")
        
        try:
            number = int(parts[0])
        except ValueError:
            sys.exit(f"Line {i+1}: first token (Number) must be integer")
        
        try:
            key = int(parts[1])
        except ValueError:
            sys.exit(f"Line {i+1}: second token (Key) must be integer")
        
        left_str = parts[2]
        right_str = parts[3]
        color = parts[4]
        
        # Проверка левого и правого сына
        if left_str != "null":
            try:
                left = int(left_str)
            except ValueError:
                sys.exit(f"Line {i+1}: Left must be 'null' or integer")
        else:
            left = None
        
        if right_str != "null":
            try:
                right = int(right_str)
            except ValueError:
                sys.exit(f"Line {i+1}: Right must be 'null' or integer")
        else:
            right = None
        
        # Проверка цвета
        if color not in ('R', 'B'):
            sys.exit(f"Line {i+1}: Color must be 'R' or 'B'")
        
        # Проверка уникальности номеров вершин
        if number in vertex_numbers:
            sys.exit(f"Duplicate vertex number: {number}")
        vertex_numbers.add(number)
        
        # Проверка, что номер вершины в [1, N]
        if number < 1 or number > n:
            sys.exit(f"Line {i+1}: Number must be in [1, N]")
        
        # Проверка сыновей: если не null, то должны быть в [1, N]
        if left is not None and (left < 1 or left > n):
            sys.exit(f"Line {i+1}: Left child must be 'null' or in [1, N]")
        if right is not None and (right < 1 or right > n):
            sys.exit(f"Line {i+1}: Right child must be 'null' or in [1, N]")
        
        # Сохраняем информацию о вершине
        vertices[number] = {
            'key': key,
            'left': left,
            'right': right,
            'color': color
        }
    
    # Проверка, что все номера от 1 до N присутствуют
    if len(vertex_numbers) != n:
        sys.exit("Not all vertex numbers from 1 to N are present")
    
    # Проверка, что дерево связано и корректно по структуре
    visited = set()
    stack = [root]
    while stack:
        node = stack.pop()
        if node in visited:
            sys.exit("Cycle detected in tree")
        visited.add(node)
        v = vertices[node]
        if v['left'] is not None:
            stack.append(v['left'])
        if v['right'] is not None:
            stack.append(v['right'])
    
    if len(visited) != n:
        sys.exit("Tree is not connected (not all vertices reachable from root)")

if __name__ == "__main__":
    validate()
