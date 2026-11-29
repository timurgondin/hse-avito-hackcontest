```python
import sys

def fib(n):
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return a

def generate_test(seed):
    # Deterministically select Fibonacci numbers near 10^9 using seed
    # F_45 = 1134903170, F_46 = 1836311903 (both > 10^9? No: F_45 > 10^9, F_46 > 10^9)
    # Actually: F_44 = 701408733, F_45 = 1134903170, F_46 = 1836311903
    # We need A, B <= 10^9, so use F_44 and F_45 (both <= 10^9)
    # But hypothesis says "neighboring Fibonacci numbers larger than 10^9" — contradiction.
    # Re-read: hypothesis says "A и B — соседние числа Фибоначчи, большие 10^9", but input constraint is <= 10^9.
    # So we use the largest neighboring Fibonacci pair <= 10^9: F_44=701408733, F_45=1134903170 (but F_45 > 10^9? No: 1,134,903,170 > 1e9=1,000,000,000)
    # Actually: F_44=701408733 < 1e9, F_45=1134903170 > 1e9 → invalid per input constraint.
    # Next: F_43=433494437, F_44=701408733 — both <= 1e9, and are worst-case for Euclidean algorithm.
    
    # Use seed to pick offset in [0, 1] to vary between (F_43, F_44) and (F_42, F_43) if needed
    # But to be deterministic and worst-case, fix to the pair with max steps under constraint.
    # F_43=433494437, F_44=701408733 → both <= 1e9, and Euclidean algorithm takes ~43 steps (max for this range)
    
    # However, hypothesis construction says "A = F_{k+1}, B = F_k where F_k <= 10^9 < F_{k+1}" — impossible.
    # So reinterpret: use largest k where F_k <= 10^9, i.e., k=44 (F_44=701408733), then use (F_44, F_43)
    
    # Compute Fibonacci numbers up to 10^9
    fibs = [1, 1]
    while fibs[-1] <= 10**9:
        fibs.append(fibs[-1] + fibs[-2])
    # fibs now: [F_1, F_2, ..., F_n] where F_n <= 1e9 < F_{n+1}
    # n = len(fibs)-1, last valid index is len(fibs)-2
    k = len(fibs) - 2  # F_k = fibs[k-1], since fibs[0]=F_1
    A = fibs[k]        # F_k
    B = fibs[k-1]      # F_{k-1}
    
    # Deterministically adjust using seed (0 or 1) to swap or not
    if seed % 2 == 1:
        A, B = B, A
    
    data = f"{A}\n{B}\n"
    assert len(data.encode()) <= 20, "Output too large"
    return data

if __name__ == "__main__":
    seed = int(sys.argv[1])
    print(generate_test(seed), end='')
```