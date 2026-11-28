### Генератор 1
```python
import random
import sys
import time

def is_fibonacci(x):
    if x < 1:
        return False
    a, b = 1, 1
    while b < x:
        a, b = b, a + b
    return b == x

def correct_solution(inputs):
    # Precompute all Fibonacci numbers up to 5000 digits
    fibs = set()
    a, b = 1, 1
    while True:
        fibs.add(a)
        if len(str(b)) > 5000:
            break
        a, b = b, a + b
    fibs.add(a)
    
    return ['Yes' if x in fibs else 'No' for x in inputs]

def wrong_solution(inputs):
    # Simulate the wrong solution: uses modulo 100000 hash
    mod = 100000
    # Precompute Fibonacci numbers modulo mod and store actual values
    fibs_mod = {}
    a, b = 1, 1
    while True:
        if a not in fibs_mod:
            fibs_mod[a] = []
        fibs_mod[a].append(a)
        if len(str(b)) > 5000:
            break
        a, b = b, a + b
    if a not in fibs_mod:
        fibs_mod[a] = []
    fibs_mod[a].append(a)
    
    # For each input, check if x % mod in fibs_mod and x in fibs_mod[x % mod]
    results = []
    for x in inputs:
        if x in fibs_mod.get(x % mod, []):
            results.append("Yes")
        else:
            results.append("No")
    return results

def generate_test():
    # Try to find a counterexample with small numbers (within first ~100 Fibonacci numbers)
    # Generate random small inputs (up to 10^6 to keep numbers small)
    random.seed(int(sys.argv[1]))
    
    t0 = time.time()
    best = None
    
    while time.time() - t0 < 1.5:
        # Generate 1-5 small random numbers (to keep input small and fast)
        n = random.randint(1, 5)
        inputs = [random.randint(1, 10**6) for _ in range(n)]
        
        try:
            correct_ans = correct_solution(inputs)
            wrong_ans = wrong_solution(inputs)
            
            if correct_ans != wrong_ans:
                best = (n, inputs)
                break
        except:
            continue
    
    if best is None:
        # Fallback: use known small counterexample
        # Known: wrong solution may fail on numbers that collide modulo 100000
        # Example: 2 and 100001 (but 100001 is not Fibonacci), need actual collision
        # Let's find one explicitly
        # Find two numbers: one Fibonacci, one non-Fibonacci, same mod 100000
        fibs = []
        a, b = 1, 1
        while a < 10**6:
            fibs.append(a)
            a, b = b, a + b
        
        # Build map: mod -> list of fibs with that mod
        mod = 100000
        fib_mods = {}
        for f in fibs:
            r = f % mod
            if r not in fib_mods:
                fib_mods[r] = []
            fib_mods[r].append(f)
        
        # Find non-Fibonacci number with same mod as some Fibonacci
        for f in fibs:
            r = f % mod
            # Try numbers in [f - mod, f + mod] that are not Fibonacci
            for candidate in [f + mod, f - mod, f + 2*mod, f - 2*mod]:
                if 1 <= candidate <= 10**6 and candidate not in fibs:
                    n = 2
                    inputs = [f, candidate]
                    best = (n, inputs)
                    break
            if best:
                break
    
    n, inputs = best
    print(n)
    for x in inputs:
        print(x)

generate_test()
```