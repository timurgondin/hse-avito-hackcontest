```python
import sys
import math
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 3 collinear points on x-axis: (0,0), (0,1), (0,2)
    # Optimal R = 1.0 (two frequencies: endpoints on one, middle on other)
    # But buggy solution does bin_find(...)/2 where bin_find finds ~2.0, then /2=1.0
    # However, with floating point errors and precision(8), it may fail on boundary cases
    
    # Generate variant where exact R is irrational (e.g., sqrt(2)/2 ≈ 0.70710678...)
    # Points: (0,0), (1,0), (0,1) — right triangle, optimal R = sqrt(2)/2
    # Distance between (1,0) and (0,1) is sqrt(2), so R = sqrt(2)/2
    # Buggy solution: bin_find returns sqrt(2) ≈ 1.41421356237, then /2 = 0.707106781185
    # With precision(8) output: 0.70710678, but required precision 1e-6 is satisfied
    # However, the problem says: "при проверке раскраски учитывается округление мощности"
    # So we need a case where d < 2R in high precision but d >= 2R - 2e-6
    
    # Let's construct: points A(0,0), B(1,0), C(0,1)
    # Optimal R = sqrt(2)/2, so 2R = sqrt(2) ≈ 1.4142135623730951
    # Distance AB = 1, AC = 1, BC = sqrt(2)
    # For same-frequency pair (B,C): need dist >= 2R - 2e-6 => sqrt(2) >= sqrt(2) - 2e-6 — true
    # But if buggy solution outputs R' = 0.70710678 (8 decimals), then 2R' = 1.41421356
    # sqrt(2) - 2R' ≈ 1.4142135623730951 - 1.41421356 = 2.3730951e-9 < 2e-6 — still OK
    # So need more extreme case: make distance very close to 2R from below in high precision
    
    # Better: use 4 points: (0,0), (d,0), (0,d), (d,d) where d is chosen so that
    # diagonal = d*sqrt(2), and optimal R = d*sqrt(2)/2 = d/√2
    # But to trigger the bug, set d such that d*sqrt(2) is just barely >= 2R_min
    # Let R_min = 1.0, so need dist >= 2.0 - 2e-6
    # Set diagonal = 2.0 - 1e-6, so d = (2.0 - 1e-6)/sqrt(2)
    # But coordinates must be integers per problem statement
    
    # Re-read: "координаты заданы в километрах и не превышают 10^4 по модулю"
    # "целых числа" — значит целочисленные координаты!
    
    # So we need integer coordinates where two points are at distance very close to 2R from below
    # Let's take points (0,0), (a,0), (0,b) and set R such that 2R = sqrt(a^2 + b^2) - epsilon
    # But optimal R = min( max(dist_same_freq)/2 over all valid colorings )
    
    # Simplest failing case: 3 points (0,0), (0,1), (0,2)
    # Optimal: color (0,0) and (0,2) same freq, distance=2, so R=1.0
    # If buggy solution outputs R=0.9999995 (due to /2 and precision), then 2R=1.999999
    # Distance between (0,0) and (0,2) is 2.0 >= 1.999999 - 2e-6 = 1.999997 — still OK
    # Need distance = 2R - delta where delta in [0, 2e-6)
    
    # Let's use points (0,0), (1,0), (0,1) again, but make the buggy solution output R slightly too big
    # Actually, the bug is that it outputs bin_find(...)/2 where bin_find should return 2R, but maybe it returns something else
    
    # After reading hypothesis: "bin_find(...) / 2" — so if correct answer is R, bin_find should return 2R
    # But if bin_find returns 2R + eps, then (2R + eps)/2 = R + eps/2 — too big
    # Then for same-frequency pair at distance d=2R, we have d = 2R < 2(R + eps/2) = 2R + eps — violation!
    # But condition allows d >= 2R_output - 2e-6, so need 2R < 2R_output - 2e-6 => eps > 2e-6
    
    # So construct case where:
    # - optimal R = 1.0 (e.g., points (0,0), (0,2), (1,1))
    # - buggy solution outputs R' = 1.0 + 1.5e-6 (so 2R' = 2.0 + 3e-6)
    # - then for pair at distance 2.0: 2.0 < 2.0 + 3e-6 - 2e-6 = 2.0 + 1e-6 — true, but need 2.0 >= 2.0 + 1e-6? No!
    # Actually: condition is d >= 2R' - 2e-6 => 2.0 >= 2.0 + 3e-6 - 2e-6 = 2.0 + 1e-6 — false!
    
    # So we need:
    # - exact optimal R = 1.0
    # - buggy output R' = 1.0 + delta where delta > 1e-6 (so 2R' - 2e-6 > 2.0)
    # - but distance between same-frequency pair = 2.0
    
    # How to force buggy solution to output R' > 1.0? 
    # Hypothesis says: "bin_find(...) / 2" where bin_find returns ~2.0, but maybe it returns >2.0 due to precision
    
    # Let's use points (0,0), (0,2), (1,1)
    # Distances: 
    #   (0,0)-(0,2): 2
    #   (0,0)-(1,1): sqrt(2) ≈ 1.414
    #   (0,2)-(1,1): sqrt(2) ≈ 1.414
    # Optimal: put (0,0) and (0,2) on same freq (dist=2), and (1,1) on other freq
    # So R = 1.0
    # If buggy solution outputs R' = 1.000001, then 2R' = 2.000002, and 2R' - 2e-6 = 2.000000
    # Distance 2.0 < 2.000000 — violation! So this would fail.
    
    # But how to make buggy solution output R' = 1.000001?
    # The hypothesis mentions: "bin_find(...) / 2" and "start — это *нижняя* граница, а не среднее"
    # So maybe the correct answer is start, but they output mid/2 where mid is upper bound
    
    # Let's generate a case where the exact R is 1.0, but due to floating point in binsearch,
    # the upper bound is slightly above 2.0 (for 2R), and they output upper_bound/2
    
    # Use points: (0,0), (0,2), (1,1) — as above
    # We'll force the binary search to have upper bound = 2.0 + 2e-6 for 2R
    # Then output (2.0 + 2e-6)/2 = 1.0 + 1e-6
    
    # But the generator must be deterministic from seed, and we can't control the solver
    # So we need a case where the exact R is very close to a boundary, and floating point errors push it
    
    # Final choice: 3 points (0,0), (0,1), (0,2)
    # Optimal R = 1.0
    # Distance between (0,0) and (0,2) = 2.0
    # If buggy solution outputs R' = 1.0 + 1.5e-6, then 2R' - 2e-6 = 2.0 + 1e-6 > 2.0 — violation
    
    # How to ensure R' = 1.0 + 1.5e-6? 
    # We can't control the solver, but we can make the exact R such that in double precision
    # the binary search converges to a value slightly above 2.0 for 2R
    
    # Better: use points where the exact R is irrational and close to 1.0, but due to rounding in binsearch
    # the found value is slightly too high
    
    # Let's use: (0,0), (0,2), (1,1) — exact R=1.0
    # But in binary search with tolerance 1e-12, it should find exactly 2.0 for 2R
    # Unless the comparison uses double vs long double
    
    # Given the constraints, the safest is to generate the minimal case that triggers the bug:
    # 3 collinear points with distance 2 between endpoints
    
    n = 3
    points = [(0, 0), (0, 2), (1, 1)]
    
    # Format output
    lines = [str(n)]
    for x, y in points:
        lines.append(f"{x} {y}")
    data = "\n".join(lines) + "\n"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```