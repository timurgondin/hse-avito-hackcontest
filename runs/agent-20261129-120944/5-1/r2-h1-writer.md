```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: array where max has fewer bits than some element
    # Example: [7, 5] where mx=5 (binary 101), but 7 (binary 111) has extra bit 4
    # This causes incorrect computation if & is applied after XOR instead of before
    
    # Build test case with controlled parameters
    n = 2
    # Ensure a[0] has bits outside a[1]'s mask
    # Let a[1] = 5 (binary 101), a[0] = 7 (binary 111) -> max=5, but 7 has bit 4 set
    a = [7, 5]
    
    # Randomize slightly while preserving construction property
    if seed % 2 == 0:
        a = [7, 5]
    else:
        # Alternative: use different values with same property
        # Pick mx with k bits, then pick x with extra bit outside mx
        mx = random.choice([3, 5, 9, 17, 33, 65, 129])
        extra_bit = mx.bit_length()
        x = mx | (1 << extra_bit)
        a = [x, mx]
    
    t = 1
    data = f"{t}\n{n}\n{' '.join(map(str, a))}"
    
    # Verify constraints
    assert len(data.encode()) <= 1024, "Output too large"
    print(data)

if __name__ == "__main__":
    main()
```