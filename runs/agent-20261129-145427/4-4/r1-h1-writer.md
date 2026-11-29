```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: large W=L=10^4, N=2 blocks
    # Block 1: covers entire floor at z=0..1
    # Block 2: covers entire floor at z=1..2
    # Both individually cover full WxL area, so either alone forms a layer
    # But naive solution with area-based coverage update will process 2*10^8 cells per event
    W, L = 10000, 10000
    N = 2
    # Generate deterministic blocks based on seed (though here fixed for worst case)
    # Block 1: (0, 0, 0, W, L, 1)
    # Block 2: (0, 0, 1, W, L, 2)
    data = f"{N} {W} {L}\n0 0 0 {W} {L} 1\n0 0 1 {W} {L} 2\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```