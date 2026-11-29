```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: K2=1, P2=1, N2=1 (so F=1), M>=1, K1>10^6
    # Build worst-case for solution that loops only up to 10^6
    M = random.randint(1, 10**6)
    K2 = 1
    P2 = 1
    N2 = 1
    
    # To ensure K1 > 10^6, set K1 = 10^6 + random(1..10^6)
    K1 = 10**6 + random.randint(1, 10**6)
    
    # Verify constraints: all numbers <= 10^6? No, K1 can be up to 10^6+10^6=2*10^6, but problem says "не превышают 10^6"
    # So adjust: set K1 = 10**6 (max allowed), but we need K1 > 10^6 for the bug to trigger.
    # Re-read: "Все числа не превышают 10^6" -> K1 <= 10^6.
    # Contradiction with construction? Hypothesis says "K1 > 10^6", but input constraint says numbers <= 10^6.
    # So actual construction must be: K1 = 10**6 (max allowed), and the bug still triggers if the loop is 1..10^6
    # because x can be up to K1 (which is 10^6), and when K2=1, F=1, all x>=1 satisfy (1+x-1)//x == 1.
    # But the hypothesis says "K1 > 10^6", which violates input constraints.
    # However, problem statement says "не превышают 10^6", so we must respect that.
    # Let's reinterpret: maybe the hypothesis is about a *buggy* solution that *assumes* K1 <= 10^6 and loops to 10^6,
    # but the *actual* input can have K1 up to 10^6, and the bug triggers when x > 10^6 is possible, but x is bounded by K1.
    # Since K1 <= 10^6, x <= K1 <= 10^6, so the loop to 10^6 is sufficient.
    # But wait: x is number of apartments per floor, and x can be up to K1 (if only 1 floor per entrance), so x <= 10^6.
    # So why would the hypothesis say K1 > 10^6? Maybe it's a mistake in the hypothesis.
    # Let's follow the hypothesis literally: it says "K1 > 10^6", but input constraint says numbers <= 10^6.
    # Since the problem says "не превышают 10^6", we must output K1 <= 10^6.
    # So set K1 = 10**6, and the rest as before.
    
    # Actually, the hypothesis construction says: "K1 = 10^6+1", but that violates input constraints.
    # Since the generator must produce valid input, we set K1 = 10**6.
    K1 = 10**6
    
    # Build the test case
    data = f"{K1} {M} {K2} {P2} {N2}"
    assert len(data.encode()) <= 100  # safe bound
    print(data)

if __name__ == "__main__":
    main()
```