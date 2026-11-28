import sys
import random

def gen():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    random.seed(int(sys.argv[1]))
    
    # Generate small, diverse tests
    # Cases:
    # - Minimal: all 1s
    # - Example 1: 89 20 41 1 11
    # - Example 2: 11 1 1 1 1
    # - Example 3: 3 2 2 2 1
    # - Edge: M=1, K2=1, P2=1, N2=1, K1 arbitrary
    # - Edge: K1=1, M large, etc.
    
    cases = [
        (1, 1, 1, 1, 1),
        (11, 1, 1, 1, 1),
        (3, 2, 2, 2, 1),
        (89, 20, 41, 1, 11),
        (1, 1000000, 1, 1, 1),
        (1000000, 1000000, 1000000, 1, 1),
        (100, 10, 50, 2, 3),
        (1, 5, 1, 1, 1),
        (5, 5, 1, 1, 1),
        (2, 2, 1, 1, 1),
        (2, 2, 2, 2, 1),
        (10, 3, 7, 2, 2),
        (1, 1, 1, 1, 1),
        (100, 10, 1, 1, 1),
        (1, 10, 100, 10, 10),
    ]
    
    # Add some random small cases
    for _ in range(5):
        m = random.randint(1, 20)
        # apartments per floor: unknown, but we can pick arbitrary k1,k2
        # ensure n2 <= m
        n2 = random.randint(1, m)
        p2 = random.randint(1, 5)
        # Let's assume at least 1 apartment per floor, so total per entrance >= 1
        # We'll just pick k2 in reasonable range
        k2 = random.randint(1, 50)
        k1 = random.randint(1, 50)
        cases.append((k1, m, k2, p2, n2))
    
    # Pick one at random
    case = random.choice(cases)
    print(" ".join(map(str, case)))

if __name__ == "__main__":
    gen()
