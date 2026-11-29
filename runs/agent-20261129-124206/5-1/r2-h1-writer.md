```python
import sys
import random

def generate_test(seed):
    random.seed(seed)
    t = 1
    n = 200000
    a = [0] * n
    
    # Construction: array with two local maxima, both less than global maximum
    # Global maximum at position ~n//2, two local maxima at positions ~n//4 and ~3n//4
    # Values: global max = 2^17-1, local maxima = 2^17-2 and 2^17-3
    
    # Set global maximum in the middle
    mid = n // 2
    a[mid] = (1 << 17) - 1
    
    # Set first local maximum at ~n//4
    first_local = n // 4
    a[first_local] = (1 << 17) - 2
    
    # Set second local maximum at ~3n//4
    second_local = 3 * n // 4
    a[second_local] = (1 << 17) - 3
    
    # Fill other positions with zeros to maximize the effect of local maxima
    # The key is that segments [first_local-1, first_local] and [second_local, second_local+1]
    # should have high interest values when computed with their own local maxima,
    # but might be incorrectly computed with the global maximum in a flawed solution
    
    # Ensure at least two elements around local maxima
    if first_local > 0:
        a[first_local - 1] = 0
    if first_local < n - 1:
        a[first_local + 1] = 0
        
    if second_local > 0:
        a[second_local - 1] = 0
    if second_local < n - 1:
        a[second_local + 1] = 0
    
    # Build the test case
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 256 * 1024 * 1024  # memory limit check
    return data

if __name__ == "__main__":
    seed = int(sys.argv[1])
    print(generate_test(seed), end='')
```