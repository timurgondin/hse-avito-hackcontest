```python
import sys
import math

def fib(n):
    a, b = 1, 1
    for _ in range(n-1):
        a, b = b, a + b
    return a

def is_fibonacci(num):
    if num < 1:
        return False
    s = int(math.isqrt(5 * num * num + 4))
    if s * s == 5 * num * num + 4:
        return True
    s = int(math.isqrt(5 * num * num - 4))
    if s * s == 5 * num * num - 4:
        return True
    return False

def generate_test(seed):
    import random
    random.seed(seed)
    
    # Generate Fibonacci numbers with >= 15 digits (k >= 75)
    # f_75 = 2111485077978050 (16 digits)
    # We'll generate numbers with up to 5000 digits, but keep total input <= 1MB
    
    # Precompute Fibonacci numbers up to ~5000 digits
    fibs = []
    a, b = 1, 1
    while len(str(a)) <= 5000:
        fibs.append(a)
        a, b = b, a + b
    
    # Find indices where fib has >= 15 digits
    start_idx = 0
    for i, f in enumerate(fibs):
        if len(str(f)) >= 15:
            start_idx = i
            break
    
    # Generate test cases: mix of Fibonacci numbers (with >=15 digits) and non-Fibonacci numbers
    n = 100000  # maximum possible given constraints
    test_cases = []
    
    # Add some Fibonacci numbers with >=15 digits
    for _ in range(50000):
        idx = random.randint(start_idx, len(fibs)-1)
        test_cases.append(str(fibs[idx]))
    
    # Add some non-Fibonacci numbers (Fibonacci+1 or random numbers)
    for _ in range(50000):
        idx = random.randint(start_idx, len(fibs)-1)
        fib_num = fibs[idx]
        # Add 1 or subtract 1 to make it non-Fibonacci
        non_fib = fib_num + 1 if random.random() < 0.5 else fib_num - 1
        test_cases.append(str(non_fib))
    
    # Shuffle
    random.shuffle(test_cases)
    
    # Build output
    data = str(len(test_cases)) + "\n" + "\n".join(test_cases)
    
    # Ensure size <= 1MB
    assert len(data.encode()) <= 1000000, f"Data size {len(data.encode())} exceeds 1MB"
    
    return data

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: generator.py SEED")
        sys.exit(1)
    
    seed = sys.argv[1]
    data = generate_test(seed)
    print(data)
```