```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 4
    # Construction for hypothesis 2: array with two equal maxima where RMQ may pick wrong index
    # [3, 5, 5, 2] - two equal maxima at positions 1 and 2 (0-indexed)
    # This triggers the bug where ST picks the right maximum due to random key
    a = [3, 5, 5, 2]
    
    # Ensure it's always this construction regardless of seed (deterministic for the bug)
    # But vary slightly to test different placements
    if seed % 2 == 0:
        a = [3, 5, 5, 2]
    else:
        a = [2, 7, 7, 1]
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```