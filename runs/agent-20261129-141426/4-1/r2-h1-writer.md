```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction for WA due to float precision issues with large z-coordinates
    # Two blocks: one with z near 1e9, one with z=0, both covering same (x,y) area
    # The WA solution may use float mid = z1 + 0.5 which loses precision for large z
    # and fails to include the first block in the range check
    
    # Use small W, L to satisfy constraints and make the test minimal
    W, L = 1, 1
    # Block 1: z1 = 10^9 - 1, z2 = 10^9 (high block)
    # Block 2: z1 = 0, z2 = 1 (low block)
    # Both cover full (0,0) to (1,1) in x,y so they can form a layer together
    # But WA solution might miss the high block due to float precision
    
    n = 2
    # Block 1: (0, 0, 999999999, 1, 1, 1000000000)
    # Block 2: (0, 0, 0, 1, 1, 1)
    
    # Generate deterministic based on seed (though here fixed for construction)
    # Ensure all constraints are met
    data = f"{n} {W} {L}\n"
    data += "0 0 999999999 1 1 1000000000\n"
    data += "0 0 0 1 1 1"
    
    print(data)

if __name__ == "__main__":
    main()
```