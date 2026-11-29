```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction for WA hypothesis: M=1, but optimal is not the cheapest per second
    # a0 = 100 (1 ruble for 100 sec), a1 = 1 (2 rubles for 1 sec)
    # Optimal: buy one card of type 0 for 1 ruble (100 >= 1)
    # But some greedy may choose type 1 first due to wrong metric
    M = 1
    a = [100] * 31
    a[1] = 1  # a1 = 1 second for 2 rubles (2^1 = 2)
    
    data = f"{M}\n"
    data += " ".join(str(x) for x in a)
    
    assert len(data.encode()) <= 1024
    print(data)

if __name__ == "__main__":
    main()
```