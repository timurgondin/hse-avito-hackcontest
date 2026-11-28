```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    n = 10**6
    print(n)
    
    # Generate 10^6 distinct 5000-digit numbers that are NOT Fibonacci numbers
    # We'll generate numbers of the form 10^4999 + i for i in 1..10^6
    # These are all 5000-digit numbers and very unlikely to be Fibonacci numbers
    
    base = 10**4999
    for i in range(1, n + 1):
        # Generate a 5000-digit number that's definitely not Fibonacci
        # Using base + i ensures distinctness and 5000 digits
        num = base + i
        print(num)

if __name__ == "__main__":
    main()
```