```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for hypothesis 2: long array with zeros followed by a large value
    # The key is to have a segment [1, k+1] where max is at position k+1 > 7501
    # so that solutions checking only segments of length <= 7500 miss it
    
    # Choose k such that k+1 > 7501, e.g., k = 7502, so total length = 7503
    k = 7502
    n = k + 1
    
    # Build array: k zeros followed by M = 2^17 (which is 131072)
    M = 1 << 17  # 131072
    a = [0] * k + [M]
    
    # For variety, randomly perturb a few elements (but keep the critical segment intact)
    # Only modify positions after k+1 if we extend, but here n = k+1 exactly
    # So just ensure the first k elements are 0 and last is M
    
    # Generate test case
    t = 1  # one test case
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    
    # Verify size constraints (though this is small)
    assert len(data.encode()) <= 1024 * 1024  # well under 256 MiB memory
    
    print(data, end='')

if __name__ == '__main__':
    main()
```