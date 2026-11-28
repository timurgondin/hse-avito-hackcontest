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
    
    # The statement constrains only the five input values themselves.  In
    # particular, N2 > M is a *contradictory but valid* input for which a
    # solution must print ``-1 -1``; rejecting it here would hide legitimate
    # countertests from the judge.

    return True

if __name__ == "__main__":
    validator()
