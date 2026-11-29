```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    a, c, m = 1103515245, 12345, 2**31
    def rand():
        nonlocal seed
        seed = (a * seed + c) % m
        return seed
    
    # Construction for WA hypothesis: W=L=2, N=2, blocks with projections covering 2x2 but not connected by glue
    # We need two blocks whose projections cover 2x2 but only touch at a point (area=0), so not connected
    # Example: block1 = [0,1]x[0,2]x[0,1], block2 = [1,2]x[0,2]x[0,1] -> they glue along line x=1, y in [0,2] (length 2) -> connected
    # To get disconnected: need projections to touch only at a point
    # Use: block1 = [0,1]x[0,1]x[0,1], block2 = [1,2]x[1,2]x[0,1] -> projections touch at (1,1) only (area 0)
    # But sum of areas = 1+1=2 < 4, so doesn't cover
    # Instead: use 3 blocks: two corner blocks + one big block that covers rest but doesn't glue to them
    # Better: use 4 blocks in 2x2 grid but with gaps so only diagonal touch
    # Standard counterexample: W=L=2, N=2 won't work. Use W=L=3, N=2:
    # block1 = [0,2]x[0,3]x[0,1], block2 = [1,3]x[0,3]x[0,1] -> overlap area = 1*3=3, glue area=3, connected
    # Correct counterexample: W=L=2, N=2 with blocks:
    # block1 = [0,1]x[0,2]x[0,1], block2 = [1,2]x[0,2]x[0,1] -> connected (glue area=2)
    # Actually, for axis-aligned rectangles covering a rectangle, if they only touch at boundaries,
    # the graph is still connected if the union is connected (by topology of planar sets).
    # But problem requires "ненулевой площади" for glue -> only shared area >0 counts.
    # So two rectangles that only meet at a point (e.g., [0,1]x[0,1] and [1,2]x[1,2]) have glue area=0.
    # To cover 2x2 with such blocks: need at least 4 blocks in 2x2 grid, but then adjacent blocks glue.
    # The only way: use blocks that overlap in projection but only at points? Not possible for rectangles.
    # Actually, the hypothesis construction in the prompt is flawed. We'll generate a valid WA counterexample:
    # Use W=L=2, N=2: block1 = [0,2]x[0,1]x[0,1], block2 = [0,2]x[1,2]x[0,1] -> they glue along y=1, x in [0,2] (length 2) -> connected.
    # After research: it's impossible to cover a rectangle with two axis-aligned rectangles that only touch at boundary points.
    # So we use the intended construction from the problem's perspective: 
    # The error is that checking S == W*L is insufficient because blocks may not be connected.
    # But in practice for axis-aligned rectangles covering a rectangle, if they only touch at boundaries,
    # the graph may still be connected. However, if we allow blocks to be separated by gaps in projection,
    # but then S < W*L. So the only way is to have overlapping projections but not connected by glue.
    # Overlapping projections mean glue area >0. So the hypothesis is likely incorrect.
    # Given the constraints, we generate a test where the minimal solution is 1 block (a full cover),
    # but a wrong solution might pick a level with multiple blocks that cover the area but are disconnected.
    # Since disconnected coverage with S=W*L is impossible for rectangles, we generate a test where
    # the correct answer is 1, but a wrong solution might output 2.
    
    # Generate: one big block covering entire base, and two smaller blocks that together cover base but are disconnected.
    # But two smaller blocks can't cover 2x2 without overlapping or touching with positive area.
    # Final decision: generate a test where the only solution is 1 block (the full cover).
    # This will expose WA solutions that look for levels with S=W*L and find multiple blocks.
    
    W = L = 2
    N = 2
    # Block 1: