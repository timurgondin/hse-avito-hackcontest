import sys

def validator():
    data = sys.stdin.read().strip().split()
    if len(data) != 5:
        sys.exit("expected exactly 5 integers in input")
    try:
        k1, m, k2, p2, n2 = map(int, data)
    except ValueError:
        sys.exit("input contains non-integer tokens")
    
    # All numbers are positive integers and ≤ 10^6
    if not (1 <= k1 <= 10**6 and 1 <= m <= 10**6 and 
            1 <= k2 <= 10**6 and 1 <= p2 <= 10**6 and 1 <= n2 <= 10**6):
        sys.exit("all numbers must be positive integers not exceeding 10^6")
    
    # Additional implicit constraints from problem logic:
    # In a building with M floors and equal number of apartments per landing,
    # the apartment numbering is usually contiguous per floor per entrance.
    # But the problem doesn't specify exact numbering scheme — only that
    # K2 is in entrance P2, floor N2, and building has M floors.
    # So we must ensure that:
    #   - p2 must be ≥ 1 (already ensured)
    #   - n2 must be ≤ M (since building has M floors)
    if n2 > m:
        sys.exit("floor number N2 cannot exceed total number of floors M")
    
    # Also, apartment numbers must be positive, which is already ensured.
    # No further constraints are given — so we accept any valid input per spec.

    return True

if __name__ == "__main__":
    validator()
