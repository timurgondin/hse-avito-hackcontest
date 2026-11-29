```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Construction from hypothesis: 3 points on a line with distance d=2, so optimal R=1.0
    # Points: (0,0), (0,2), (0,4) -> distances: 2, 2, 4. Optimal R=1.0 (d/2 where d=2)
    # This creates a case where dist == 2R for the outer points, which should NOT be connected in the graph
    n = 3
    coords = [(0, 0), (0, 2), (0, 4)]
    
    # Output the test case
    print(n)
    for x, y in coords:
        print(x, y)

if __name__ == "__main__":
    main()
```