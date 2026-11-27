import sys

def validate():
    data = sys.stdin.read().strip().split('\n')
    idx = 0
    
    # Первая строка — N
    if idx >= len(data):
        sys.exit("MISSING_N")
    try:
        N = int(data[idx])
    except ValueError:
        sys.exit("N_NOT_INTEGER")
    idx += 1
    
    # 1 <= N <= 1000
    if not (1 <= N <= 1000):
        sys.exit("N_OUT_OF_RANGE")  # "1 <= N <= 1000"
    
    # Следующие N строк — имена файлов
    filenames = []
    for i in range(N):
        if idx >= len(data):
            sys.exit(f"MISSING_FILENAME_{i+1}")
        name = data[idx]
        idx += 1
        
        # Имена состоят только из строчных латинских букв
        if not all('a' <= c <= 'z' for c in name):
            sys.exit(f"INVALID_FILENAME_{i+1}_CHAR")  # "Имена состоят только из строчных латинских букв"
        
        # Длина не превосходит 2000
        if len(name) > 2000:
            sys.exit(f"FILENAME_{i+1}_TOO_LONG")  # "Длина каждого имени не превосходит 2000 символов"
        
        filenames.append(name)
    
    # Проверка различности имён
    if len(filenames) != len(set(filenames)):
        sys.exit("DUPLICATE_FILENAMES")  # "Все имена файлов различны"
    
    # Следующая строка — k
    if idx >= len(data):
        sys.exit("MISSING_K")
    try:
        k = int(data[idx])
    except ValueError:
        sys.exit("K_NOT_INTEGER")
    idx += 1
    
    # 1 <= k <= 10
    if not (1 <= k <= 10):
        sys.exit("K_OUT_OF_RANGE")  # "1 <= k <= 10"
    
    # Последняя строка — k целых чисел a1..ak
    if idx >= len(data):
        sys.exit("MISSING_SEQUENCE")
    seq_line = data[idx].split()
    if len(seq_line) != k:
        sys.exit("SEQUENCE_LENGTH_MISMATCH")  # "последняя строка содержит k целых чисел"
    
    a = []
    for i, s in enumerate(seq_line):
        try:
            val = int(s)
        except ValueError:
            sys.exit(f"A_{i+1}_NOT_INTEGER")
        # 1 <= a_i <= N
        if not (1 <= val <= N):
            sys.exit(f"A_{i+1}_OUT_OF_RANGE")  # "1 <= a_i <= N"
        a.append(val)
    
    # Все проверки пройдены
    return True

if __name__ == "__main__":
    validate()
    sys.exit(0)
