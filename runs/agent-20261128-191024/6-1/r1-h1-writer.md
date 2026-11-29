```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: M=1, a0=2, others=1
    # But to make it more robust and avoid accidental fixes, we randomize slightly
    # while preserving the core structure: one expensive card (index 0) with high cost per second,
    # and cheaper cards (indices 1..30) with lower cost per second
    
    M = 1
    
    # Build a list where a[0] is relatively large, others are small
    # The key is that cost per second for index 0 is 2^0 / a0 = 1/a0, 
    # but we want a0 to be large so that cost per second is small for index 0
    # Wait, no: the hypothesis says a0=2, others=1, so:
    # card0: time=2, cost=1 -> cost/time=0.5
    # card1: time=1, cost=2 -> cost/time=2.0
    # So greedy by cost/time would pick card0 first, but optimal is card1 for M=1
    
    # Let's construct exactly as in the hypothesis:
    a = [2] + [1] * 30
    
    # But to make it a valid test that works for any seed (deterministic),
    # we'll use the construction directly without randomness
    # However, the problem says "build from construction, randomize only free parameters"
    # Here the free parameter is which index has the "bad" property
    
    # Let's make it slightly more general: pick a random index i where we put a large value,
    # and set others to 1, but keep M=1
    
    # Actually, to match the hypothesis exactly, we'll use:
    # M=1, a[0]=2, a[1..30]=1
    
    # But to avoid hardcoding, let's use seed to pick the "special" index
    # However, the hypothesis specifically uses index 0, so we'll stick to that
    
    # Generate the input
    a_str = " ".join(map(str, a))
    data = f"{M}\n{a_str}\n"
    
    # Ensure output is within reasonable size (it's tiny)
    assert len(data.encode()) <= 1024
    
    print(data, end='')

if __name__ == "__main__":
    main()
```