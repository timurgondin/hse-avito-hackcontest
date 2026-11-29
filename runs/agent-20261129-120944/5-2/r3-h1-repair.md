```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    def rng():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        return seed
    
    t = 1
    n = 200000
    a = []
    mx_val = (1 << 18) - 1
    for i in range(n):
        val = rng() % (1 << 18)
        a.append(val)
    
    # Construction for WA hypothesis: create array where max is in the middle
    # and elements have bits outside max
    # Use construction: [1, 3, 2] as per hypothesis
    # But scale to max size: create array with max in middle and elements having extra bits
    # For simplicity, use pattern that triggers the bug: [1, 3, 2] repeated
    # But need n=200000, so fill with pattern that has many local maxima with extra bits
    
    # Simpler: create array where a[i] = 3 for i=1, and others = 1 or 2
    # But need to ensure max is not at edge
    a = [0] * n
    # Set middle element to max value with many bits
    mid = n // 2
    a[mid] = mx_val
    # Set neighbors to values that have bits outside some potential max
    # But to trigger the bug, need elements where a[i] & mx != a[i]
    # So set neighbors to values with bits outside mx_val? Not possible since mx_val is all 1s
    
    # Instead, use construction from hypothesis: [1, 3, 2]
    # Create array: [1, 3, 2] repeated
    pattern = [1, 3, 2]
    for i in range(n):
        a[i] = pattern[i % 3]
    
    # Ensure n is even? No, n can be any >=2
    # But need to satisfy n=200000
    # Recalculate to fill exactly n elements
    a = [pattern[i % 3] for i in range(n)]
    
    data = f"1\n{n}\n{' '.join(map(str, a))}"
    assert len(data.encode()) <= 2 * 1024 * 1024  # 2 MiB limit
    print(data)

if __name__ == "__main__":
    main()
```