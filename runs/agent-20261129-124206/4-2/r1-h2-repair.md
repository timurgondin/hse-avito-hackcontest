```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA: 3 blocks where minimal cover requires non-prefix selection
    # but wrong code stops at first prefix with k == mx and sum == W*L (which may not be full cover)
    W, L = 10, 10
    N = 3
    
    # Block 1: covers [0,5]x[0,5] at z=[0,1]
    # Block 2: covers [5,10]x[0,5] at z=[0,1]
    # Block 3: covers [0,10]x[5,10] at z=[1,2]
    
    # This way: 
    # - First two blocks together cover bottom half (z in [0,1])
    # - Third block alone covers top half (z in [1,2])
    # - Minimal cover is 2 blocks (blocks 1 and 2) for bottom layer
    # - But if sorted by z, prefix with k=2 has sum=25+25=50 < 100, so wrong code continues
    # - Prefix with k=3 has sum=50+50=100, and if mx=2, it stops at k=3 incorrectly
    
    # Actually, to trigger the bug: make prefix with k=2 have sum=100 but not full cover
    # Let's use overlapping projections that sum to 100 but leave a hole
    
    # Block 1: [0,6]x[0,6] -> area=36
    # Block 2: [4,10]x[4,10] -> area=36
    # Block 3: [0,10]x[0,4] U [0,4]x[4,10] is not possible as single block
    
    # Better: use 3 blocks where two cover the same area but together miss a corner
    # Block 1: [0,8]x[0,8] -> area=64
    # Block 2: [2,10]x[2,10] -> area=64
    # Sum = 128 > 100, but union = 10*10 - 2*2 = 96 < 100 (missing corner 0-2x0-2 and 8-10x8-10? No)
    
    # Let's do:
    # Block 1: [0,7]x[0,7] -> 49
    # Block 2: [3,10]x[3,10] -> 49
    # Union = 7*7 + 4*4 + 4*4 = 49+16+16=81? No, better calculate:
    # Union = 7*7 + (10-3)*(10-3) - (7-3)*(7-3) = 49 + 49 - 16 = 82
    
    # To get sum=100 but union<100: need two blocks with overlap=28
    # Block 1: [0,10]x[0,5] -> 50
    # Block 2: [0,10]x[5,10] -> 50
    # Union = 100, no hole
    
    # The classic: L-shaped coverage with 3 blocks
    # Block 1: [0,6]x[0,10] -> 60
    # Block 2: [0,10]x[0,6] -> 60
    # Block 3: [6,10]x[6,10] -> 16
    # Union = 60+60-36 + 16 = 100? 60+60-36=84, +16=100
    # But minimal cover is 2 blocks? No, blocks 1 and 2 cover everything except [6,10]x[6,10]
    # So need all 3, but if we have only blocks 1 and 2, sum=120, union=84
    
    # Let's create case where:
    # - Sorted by z: block1, block2, block3
    # - After block1: sum=50, union=50
    # - After block2: sum=100, union=84 (missing corner)
    # - After block3: sum=116, union=100
    
    # So wrong code: finds mx=2 (minimal k where sum>=100), then at k=2 sees sum=100 and stops,
    # but union=84<10