```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction: two large consecutive numbers (coprime), max possible B
    # A = 10^9, B = 10^9 - 1 (guaranteed coprime)
    A = 10**9
    B = 10**9 - 1
    
    # Format: two lines, each with one number
    data = f"{A}\n{B}\n"
    # No explicit size limit in problem statement, but we assume reasonable limit
    # Just output the test
    print(data, end='')

if __name__ == "__main__":
    main()
```