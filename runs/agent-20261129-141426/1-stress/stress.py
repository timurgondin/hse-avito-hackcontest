import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    random.seed(int(sys.argv[1]))
    
    if random.random() < 0.7:
        n = random.randint(0, 8)
    else:
        n = random.randint(0, 30)
    
    if n == 0:
        print(0)
        return
    
    case = random.choice(['random', 'sorted', 'reversed', 'duplicates', 'boundary', 'all_equal'])
    
    if case == 'random':
        arr = []
        for _ in range(n):
            arr.append(random.randint(-10**9, 10**9))
    elif case == 'sorted':
        arr = []
        for _ in range(n):
            arr.append(random.randint(-10**9, 10**9))
        arr.sort()
    elif case == 'reversed':
        arr = []
        for _ in range(n):
            arr.append(random.randint(-10**9, 10**9))
        arr.sort(reverse=True)
    elif case == 'duplicates':
        base = []
        for _ in range(random.randint(1, min(n, 5))):
            base.append(random.randint(-10**9, 10**9))
        arr = []
        for _ in range(n):
            arr.append(random.choice(base))
    elif case == 'boundary':
        arr = []
        for _ in range(n):
            arr.append(random.choice([-10**9, -1, 0, 1, 10**9]))
    elif case == 'all_equal':
        x = random.randint(-10**9, 10**9)
        arr = [x] * n
    
    print(n)
    print(" ".join(map(str, arr)))

if __name__ == "__main__":
    main()