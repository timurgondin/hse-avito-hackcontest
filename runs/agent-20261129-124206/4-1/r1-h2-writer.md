```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: create scenario where early z-level has full coverage with more blocks,
    # but later z-level has full coverage with fewer blocks.
    # Example: 
    #   Block 1: [0,0,0,10,10,2]  -> covers z in [0,2)
    #   Block 2: [0,0,1,5,10,3]   -> covers z in [1,3)
    #   Block 3: [5,0,1,10,10,3]  -> covers z in [1,3)
    # At z=0.5: only block1 -> area=100 (1 block)
    # At z=1.5: all 3 blocks -> area=100+50+50=200 (3 blocks)
    # At z=2.5: blocks2+3 -> area=50+50=100 (2 blocks)
    # So minimal blocks = 1 (at z=0.5), but we want case where minimal is NOT at first full coverage.
    #
    # Let's adjust: make block1 cover [0,0,0,10,10,3] (3 blocks total at z=1.5)
    # Block2: [0,0,1,5,10,2] (covers z in [1,2))
    # Block3: [5,0,1,10,10,2] (covers z in [1,2))
    # At z=0.5: only block1 -> area=100 (1 block)
    # At z=1.5: all 3 blocks -> area=100+50+50=200 (3 blocks)
    # At z=2.5: only block1 -> area=100 (1 block)
    # Still minimal=1.
    #
    # We need: first full coverage has more blocks than later full coverage.
    # Let's do:
    # Block1: [0,0,0,10,10,1]  -> covers [0,1)
    # Block2: [0,0,1,5,10,3]   -> covers [1,3)
    # Block3: [5,0,1,10,10,3]  -> covers [1,3)
    # At z=0.5: block1 only -> area=100 (1 block)
    # At z=1.5: all 3 blocks -> area=100+50+50=200 (3 blocks)
    # At z=2.5: blocks2+3 -> area=50+50=100 (2 blocks)
    # So first full coverage is at z=0.5 with 1 block, but we want case where first full coverage is NOT minimal.
    #
    # New idea: make first full coverage have 3 blocks, later have 2 blocks.
    # Block1: [0,0,0,5,10,2]   -> covers [0,2)
    # Block2: [5,0,0,10,10,2]  -> covers [0,2)
    # Block3: [0,0,1,10,5,3]   -> covers [1,3)
    # Block4: [0,5,1,10,10,3]  -> covers [1,3)
    # At z=0.5: blocks1+2 -> area=50+50=100 (2 blocks)
    # At z=1.5: all 4 blocks -> area=50+50+100+100=300 (4 blocks)
    # At z=2.5: blocks3+4 -> area=100+100=200 (2 blocks)
    # Still minimal=2.
    #
    # Let's try: 
    # Block1: [0,0,0,10,10,1]  -> covers [0,1)
    # Block2: [0,0,2,5,10,3]   -> covers [2,3)
    # Block3: [5,0,2,10,10,3]  -> covers [2,3)
    # At z=0.5: block1 -> area=100 (1 block)
    # At z=2.5: blocks2+3 -> area=50+50=100 (2 blocks)
    # So minimal=1 at z=0.5.
    #
    # To get first full coverage with more blocks, we need:
    # - At some low z: coverage with many blocks
    # - At some higher z: coverage with fewer blocks
    #
    # Let's do:
    # Block1: [0,0,0,5,5,2]    -> covers [0,2)
    # Block2: [5,0,0,10,5,2]   -> covers [0,2)
    # Block3: [0,5,0,5,10,2]   -> covers [0,2)
    # Block4: [5,5,0,10,10,2]  -> covers [0,2)
    # Block5: [0,0,1,10,10,2]  -> covers [1,2)
    # At z=0.5: blocks1-4 -> area=25*4=100 (4 blocks)
    # At z=1.5: all 5 blocks -> area=25*4+100=200 (5 blocks)
    # At z=2.5: none -> no coverage
    # Still minimal=4.
    #
    # Final idea: 
    # Block1: [0,0,0,10,10,1]  -> covers [0,1)
    # Block2: [0,0,2,5,10,3]   -> covers [2,3)
    # Block3: [5,0,2,10,10,3]  -> covers [2,3)
    # Block4: [0,0,1,5,5,2]    -> covers [1,2)
    # Block5: [5,0,1,10,5,2]   -> covers [1,2)
    # Block6: [0,5,1,5,10,2]   -> covers [1,2)
   