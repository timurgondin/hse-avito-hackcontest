```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction for WA: 3 blocks with overlapping projections, sum of areas = W*L, but union < W*L
    # W=2, L=2, total area=4
    # Block1: (0,0,0)-(1,2,1) -> area=2
    # Block2: (1,0,0)-(2,2,1) -> area=2
    # Block3: (0,0,0)-(2,1,1) -> area=2 (overlaps with both)
    # Sum = 2+2+2 = 6 > 4, but we need sum = 4 for the hypothesis trigger
    # Better: W=2, L=2, blocks:
    # Block1: (0,0,0)-(2,1,1) -> area=2
    # Block2: (0,1,0)-(2,2,1) -> area=2
    # Block3: (0,0,0)-(1,2,1) -> area=2 (overlaps with both above)
    # Sum = 6, but we want sum = 4. Let's use W=1, L=2:
    # W=1, L=2, total area=2
    # Block1: (0,0,0)-(1,1,1) -> area=1
    # Block2: (0,1,0)-(1,2,1) -> area=1
    # Block3: (0,0,0)-(1,2,1) -> area=2
    # Sum = 1+1+2 = 4 = 2*2, but union = 2 (full coverage), so not good.
    # Need: union < W*L, sum = W*L
    # W=2, L=2, blocks:
    # Block1: (0,0,0)-(2,1,1) -> area=2
    # Block2: (0,1,0)-(2,2,1) -> area=2
    # Block3: (0,0,0)-(1,1,1) -> area=1 (inside block1)
    # Sum = 2+2+1 = 5 > 4. Not good.
    # Let's use W=3, L=2, total area=6
    # Block1: (0,0,0)-(3,1,1) -> area=3
    # Block2: (0,1,0)-(3,2,1) -> area=3
    # Block3: (0,0,0)-(2,1,1) -> area=2 (subset of block1)
    # Sum = 3+3+2 = 8 > 6.
    # We need sum = 6 and union < 6.
    # W=2, L=3, total area=6
    # Block1: (0,0,0)-(2,2,1) -> area=4
    # Block2: (0,2,0)-(2,3,1) -> area=2
    # Block3: (0,0,0)-(1,2,1) -> area=2 (subset of block1)
    # Sum = 4+2+2 = 8 > 6.
    # Try: W=2, L=2, blocks:
    # Block1: (0,0,0)-(2,1,1) -> area=2
    # Block2: (0,1,0)-(2,2,1) -> area=2
    # Block3: (0,0,0)-(2,2,1) -> area=4
    # Sum = 2+2+4 = 8 > 4.
    # The key is overlapping projections. Let's use:
    # W=2, L=2, blocks:
    # Block1: (0,0,0)-(1,2,1) -> area=2
    # Block2: (1,0,0)-(2,2,1) -> area=2
    # Block3: (0,0,0)-(2,1,1) -> area=2
    # Sum = 6, union = 4 (full coverage). Not good.
    # Need union < 4. So make a gap.
    # W=3, L=2, total area=6
    # Block1: (0,0,0)-(2,1,1) -> area=2
    # Block2: (1,0,0)-(3,1,1) -> area=2
    # Block3: (0,1,0)-(3,2,1) -> area=3
    # Union = 2+2+3 - overlaps. Overlap1: (1,0)-(2,1) = 1, overlap2: none with block3? 
    # Block1 and block3: (0,1