```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction for WA: level z1 has more blocks than z2, but z1 is checked first
    # Example: 3 blocks, minimal set is 2 blocks at higher z
    # Block 1: [0,0,0,10,10,1]  -> covers z in [0,1]
    # Block 2: [0,0,1,5,10,2]  -> covers z in [1,2]
    # Block 3: [5,0,1,10,10,2] -> covers z in [1,2]
    # At z=0.5: only block 1 -> area=100 (w*l=100), needs 1 block
    # At z=1.5: blocks 2 and 3 -> area=50+50=100, needs 2 blocks
    # But if we make block 1 cover [0,0,0,10,10,2] instead:
    # Block 1: [0,0,0,10,10,2] -> covers z in [0,2]
    # Block 2: [0,0,2,5,10,3]  -> covers z in [2,3]
    # Block 3: [5,0,2,10,10,3] -> covers z in [2,3]
    # At z=1.5: blocks 1,2,3 -> area=100+50+50=200 (not 100)
    # At z=2.5: blocks 2,3 -> area=100, needs 2 blocks
    # At z=0.5: only block 1 -> area=100, needs 1 block -> not good for WA
    # Let's make block 1 cover [0,0,0,10,10,1], block 2 and 3 cover [1,2] with overlap
    # But need z=1.5 to have area=100 with 3 blocks, and z=2.5 to have area=100 with 2 blocks
    # Actually: block 1: [0,0,0,10,10,1], block 2: [0,0,1,5,10,2], block 3: [5,0,1,10,10,2]
    # Events: z=0 (start1), z=1 (start2, start3, end1), z=2 (end2, end3)
    # At z=0.5: only block1 -> area=100 (1 block)
    # At z=1.5: block1, block2, block3 -> area=100+50+50=200 (3 blocks)
    # At z=2.5: none -> area=0
    # Not good. Let's try:
    # Block 1: [0,0,0,10,10,1] -> covers [0,1]
    # Block 2: [0,0,0,5,10,2]  -> covers [0,2]
    # Block 3: [5,0,0,10,10,2] -> covers [0,2]
    # At z=0.5: all 3 blocks -> area=100+50+50=200
    # At z=1.5: blocks 2 and 3 -> area=100 (2 blocks)
    # At z=2.5: none
    # Still not. Need z=1.5 to have area=100 with 3 blocks, and z=2.5 to have area=100 with 2 blocks.
    # How about:
    # Block 1: [0,0,0,10,10,1] -> covers [0,1]
    # Block 2: [0,0,1,5,10,2]  -> covers [1,2]
    # Block 3: [5,0,1,10,10,2] -> covers [1,2]
    # Block 4: [0,0,2,10,10,3] -> covers [2,3]
    # Events: z=0 (1), z=1 (2,3, end1), z=2 (4, end2, end3), z=3 (end4)
    # At z=0.5: block1 -> area=100 (1 block)
    # At z=1.5: blocks2,3 -> area=100 (2 blocks)
    # At z=2.5: blocks2,3,4? No, blocks2,3 end at z=