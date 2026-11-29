```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: K2=1, P2=1, N2=1 (so F=1), M>=1, K1>=2
    # We'll choose M and K1 such that there are multiple valid solutions for a (quar per floor)
    # For K2=1, P2=1, N2=1: F = (P2-1)*M + N2 = 1, so 1//a == 1 => a=1 is only solution for a>=1?
    # Actually: F = (P2-1)*M + N2 = 1, and F = (K2 + a - 1) // a = (1 + a - 1) // a = a // a = 1 for any a>=1
    # So any a>=1 is valid for the second call.
    # For K1, we need to find P1, N1 such that:
    #   P1 = (K1 + a - 1) // (a * M)
    #   N1 = (K1 - (P1-1)*a*M + a - 1) // a  (or simpler: ((K1-1) % (a*M)) // a + 1)
    # But since a can be any value >=1, we need to find cases where multiple (P1, N1) pairs are possible.
    
    # Let's pick M=1 (single floor per entrance), then:
    #   For any a>=1: F = 1, and (1 + a - 1) // a = 1, always true.
    #   For K1, with M=1: 
    #       P1 = (K1 + a - 1) // a = ceil(K1/a)
    #       N1 = ((K1-1) % a) + 1
    #   Different a give different (P1, N1) pairs.
    
    # Example: M=1, K1=10, K2=1, P2=1, N2=1
    #   a=1: P1=10, N1=1
    #   a=2: P1=5, N1=1
    #   a=3: P1=4, N1=1
    #   a=4: P1=3, N1=1
    #   a=5: P1=2, N1=1
    #   a=6..10: P1=2..1, N1=1
    #   a>10: P1=1, N1=K1=10 (but N1 must be <= M=1, so only a>=10 gives N1=10 which is invalid)
    #   So valid a are those where N1 <= M=1 => N1=1 => (K1-1) % a + 1 = 1 => (K1-1) % a = 0
    #   So a must divide K1-1.
    #   For K1=10: K1-1=9, divisors: 1,3,9 => a=1,3,9
    #   a=1: P1=10, N1=1
    #   a=3: P1=4, N1=1
    #   a=9: P1=2, N1=1
    #   So multiple solutions => output should be "0 0" (not unique)
    
    # Let's pick K1=4, M=1, K2=1, P2=1, N2=1
    #   K1-1=3, divisors: 1,3
    #   a=1: P1=4, N1=1
    #   a=3: P1=2, N1=1
    #   Two solutions => not unique => output "0 0"
    
    # But the hypothesis says the wrong code only considers a=1, so it would output (4,1) only.
    # We want a test where the correct answer is "0 0" (non-unique) but the wrong code outputs something else.
    
    # Let's pick K1=2, M=1, K2=1, P2=1, N2=1
    #   K1-1=1, divisors: 1
    #   Only a=1: P1=2, N1=1
    #   Unique solution => output "2 1"
    #   Wrong code would also find a=1 and output "2 1" — not a counterexample.
    
    # Let's pick K1=3, M=1, K2=1, P2=1, N2=1
    #   K1-1=2, divisors: 1,2
    #   a=1: P1=3, N1=1
    #   a=2: P1=2, N1=2 (but M=1, so N1=2 > M=1 => invalid)
    #   So only a=1 is valid => unique solution "3 1"
    
    # Let's pick M=2, K1=5, K2=1, P2=1, N2=1
    #   For K2=1, P2=1, N2=1: F=1, and (1+a-1)//a = 1, always true for any a>=1.
    #   For K1=5, M=2:
    #       P1 = ceil(5 / (2*a))
    #       N1 = ((5-1) % (2*a)) // a + 1 = (4 % (2*a)) // a + 1
    #   Let's try a=1: 
    #       P1 = ceil(5/2)=3, N1 = (4 % 2)//1 + 1 = 0+1=1 -> (3,1)
    #   a=2:
    #       P1 = ceil(5/4)=2, N1 = (4 % 4)//2 + 1 = 0//2+1=1 -> (2,1)
    #   a=3:
    #       P1 = ceil(5/6)=1, N1 = (4 % 6)//3 + 1 = 4//3+1=1+1=2 -> (1,2)
    #   a=4:
    #       P1 = ceil(5/8)=1, N1 = (4 % 8)//4 + 1 = 4//4+1=1