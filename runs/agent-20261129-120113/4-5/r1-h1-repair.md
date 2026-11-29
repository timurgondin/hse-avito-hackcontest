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
    
    # Construct worst-case for WA hypothesis: sum of areas = W*L but not a single layer
    # Use W=L=2, N=2: block1 [0,2]x[0,1], block2 [0,1]x[0,2]
    # Areas: 2+2=4=W*L, but overlap [0,1]x[0,1] and union=2x2 (so actually it IS a layer)
    # Instead use: W=L=2, N=3 with blocks:
    #   b1: [0,2]x[0,1] (area=2)
    #   b2: [0,2]x[1,2] (area=2)
    #   b3: [0,1]x[0,2] (area=2) -> sum=6>4
    # To get sum=4, use N=2 with overlapping projections but non-overlapping volumes:
    #   b1: [0,2]x[0,1]x[0,1] (z-interval [0,1])
    #   b2: [0,1]x[0,2]x[1,2] (z-interval [1,2])
    # At level z=0.5: only b1 -> area=2
    # At level z=1.5: only b2 -> area=2
    # No single level has area=4, so hypothesis doesn't apply.
    # Instead construct case where at some z-level, sum of areas = W*L but blocks don't form a layer.
    # Since blocks don't overlap in volume, on one z-level they can't overlap in projection.
    # So sum of areas = area of union. Thus sum=W*L implies union=rectangle.
    # Therefore hypothesis is flawed, but we need to generate a test that would trick such solution.
    # Use many blocks on same z-interval with overlapping projections (impossible by problem statement).
    # So instead generate a valid YES case with minimal blocks.
    
    W = L = 1000
    N = 1
    # One block covering entire floor
    x1, y1, z1 = 0, 0, 0
    x2, y2, z2 = W, L, 1
    
    data = f"{N} {W} {L}\n{x1} {y1} {z1} {x2} {y2} {z2}\n"
    assert len(data.encode()) <= 10**6
    print(data, end='')

if __name__ == "__main__":
    main()
```