```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction for Hypothesis 2: WA due to float precision issues with large z
    # n=2, W=1, L=1; block1: (0,0,10^9-1,1,1,10^9), block2: (0,0,0,1,1,1)
    # Use seed to vary only non-critical parts (e.g., coordinates within constraints)
    # but keep the critical structure: one block at very high z, one at low z
    # Ensure all constraints are met: non-overlapping blocks, integer coords, etc.
    
    # Deterministic variation based on seed (minimal variation to keep trigger valid)
    # Keep W=1, L=1, N=2 fixed for trigger
    # Vary only the low block's z2 (must be < high block's z1)
    # High block: z1 = 10^9 - 1, z2 = 10^9
    # Low block: z2 = 1 + (seed % 1000)  # small value, < 10^9 - 1 for seed < 10^6
    # Ensure z2_low < z1_high: 1 + (seed % 1000) < 10^9 - 1 always true for seed < 10^6
    # Use seed to permute block order (but problem says "номера в порядке входа")
    # So keep block1 = high block, block2 = low block to match construction
    
    W, L = 1, 1
    N = 2
    z1_high = 10**9 - 1
    z2_high = 10**9
    z2_low = 1 + (seed % 1000)  # small, positive, < z1_high
    # Ensure z2_low > z1_low (z1_low=0): always true since z2_low >= 1
    
    # Coordinates: block1 (high z), block2 (low z)
    # Block1: (0,0,z1_high,1,1,z2_high)
    # Block2: (0,0,0,1,1,z2_low)
    # All blocks non-overlapping (z-ranges disjoint: [0, z2_low] and [z1_high, z2_high] with z2_low < z1_high)
    
    data = f"{N} {W} {L}\n"
    data += f"0 0 {z1_high} 1 1 {z2_high}\n"
    data += f"0 0 0 1 1 {z2_low}\n"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```