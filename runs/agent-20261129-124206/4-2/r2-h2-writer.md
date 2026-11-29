```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 2: WA due to using sum of areas instead of union area
    # We need a case where:
    # - Three blocks
    # - Their projections overlap partially
    # - Sum of areas = W*L, but union < W*L (so not full coverage)
    # - Any two blocks have union < W*L
    # - All three together have sum = W*L but union < W*L
    
    # Example: W=2, L=2, total area=4
    # Block1: [0,1]x[0,2] area=2
    # Block2: [1,2]x[0,2] area=2
    # Block3: [0,2]x[0,1] area=4 (but we need area=2 to make sum=2+2+2=6 != 4)
    # Let's try: W=3, L=2, total=6
    # Block1: [0,2]x[0,1] area=2
    # Block2: [1,3]x[0,1] area=2
    # Block3: [0,3]x[1,2] area=3 -> sum=7 != 6
    
    # Better: W=2, L=2, total=4
    # Block1: [0,2]x[0,1] area=2
    # Block2: [0,1]x[0,2] area=2
    # Block3: [1,2]x[0,2] area=2
    # Sum=6, union=4 (full coverage), but we want union<4
    
    # Let's use overlapping in a way that creates a hole:
    # W=3, L=3, total=9
    # Block1: [0,2]x[0,2] area=4
    # Block2: [1,3]x[0,2] area=4
    # Block3: [0,3]x[1,3] area=6 -> sum=14, not 9
    
    # Correct construction:
    # W=2, L=2, total=4
    # Block1: [0,2]x[0,1] area=2
    # Block2: [0,1]x[0,2] area=2
    # Block3: [1,2]x[0,2] area=2
    # Sum=6, but we need sum=4. So scale down:
    # Make blocks smaller:
    # Block1: [0,1]x[0,2] area=2
    # Block2: [1,2]x[0,2] area=2
    # Block3: [0,2]x[0,1] area=2
    # Sum=6, union=4 (full coverage)
    
    # To get sum=4 but union<4, we need overlapping:
    # W=2, L=2, total=4
    # Block1: [0,2]x[0,1] area=2
    # Block2: [0,2]x[0,1] area=2 (identical, but problem says non-overlapping positions)
    # So we cannot have identical blocks.
    
    # New idea: use 4 blocks, but minimal set is 3 with sum=4, union<4
    # But problem says minimal number mx, and we want case where code stops at k=mx but coverage incomplete
    
    # Let's use:
    # W=2, L=2, total=4
    # Block1: [0,1]x[0,2] area=2
    # Block2: [1,2]x[0,2] area=2
    # Block3: [0,2]x[0,1] area=2
    # Block4: [0,2]x[1,2] area=2
    # Sum of any 3 = 6, but union of any 3 = 4 (full coverage)
    
    # Correct construction from hypothesis:
    # Three blocks where:
    # - Sum of areas = 4 (W*L)
    # - But union < 4 (has a hole)
    # - Any two blocks have union < 4
    
    # W=2, L=2
    # Block1: [0,2]x[0,1] area=2
    # Block2: [0,1]x[0,2] area=2
    # Block3: [1,2]x[0,2] area=2
    # Sum=6, not 4. So we need to reduce areas.
    
    # Let's use fractional coordinates? No, integers only.
    
    # Alternative: W=3, L=2, total=6
    # Block1: [0,2]x[0,1] area=2
    # Block2: [1,3]x[0,1] area=2
    # Block3: [0,3]x[1,2] area=3
    # Sum=7, still not 6.
    
    # Block1: [0,2]x[0,1] area=2
    # Block2: [1,3]x[0,1] area=2
    # Block3: [0,3]x[1,2] area=2 (but [0,3]x[1,2] has area=3)
    
    # Let's use:
    # W=2, L=2, total=4
    # Block1: [0,2]x[0,1] area=2
    # Block2: [0,1]x[0,2] area=2
    # Block3: [1,2]x[0,2] area=2
    # Sum=6, but we want sum=4. So we need blocks with smaller areas.
    
    # How about:
    # Block1: [0,1]x[0,2] area=2
    # Block2: [1,2]x[0,2] area=2
    # Block3: [0,2]x[0,1] area=2
    # Sum=6, union=4 (full coverage)
    
    # To get sum=4, we need areas that sum to 4.
    # Let's try:
    # Block1: [0,1]x[0,2] area=2
    # Block2: [1,2]x[0,2] area=2