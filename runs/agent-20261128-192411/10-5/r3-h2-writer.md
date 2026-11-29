```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: degenerate polygon (all vertices on one horizontal line y=c)
    # point (x0, c) lies strictly between two vertices (not coinciding with any)
    # and c != p.y -> algorithm fails to detect point on edge
    
    # Choose horizontal line y = c
    c = random.randint(-1000, 1000)
    
    # Choose point on the same line y=c but with different y-coordinate for test point
    # Actually, per construction: point should be on the line y=c, but algorithm checks
    # with condition that requires p.y == c, so we need to make test point have y != c
    # Wait: construction says "point (x0, c) lies strictly between two vertices" and "c != p.y"
    # This is contradictory. Let me re-read.
    # "точка (x0, c) лежит строго между двумя вершинами (не совпадает ни с одной), и c ≠ p.y"
    # This means: polygon vertices on line y=c, point has coordinates (x0, p_y) where p_y != c
    # But then point is NOT on the polygon edge, it's off the line.
    # Re-reading mechanism: "проверка ... не охватывает случаи, когда p1.y == p2.y != p.y"
    # So the bug is: when edge is horizontal (p1.y == p2.y) but p.y != p1.y, the edge-check fails
    # and ray-casting count gives even number (0), so returns NO even if point is inside?
    # But if polygon is degenerate (all points on one line), it has zero area, so no point is "inside"
    # The problem likely considers "inside" as strictly interior, and boundary as separate.
    # But the task says "находится внутри многоугольника" — usually in programming contests,
    # "inside" excludes boundary, and boundary is handled separately. But the problem statement
    # doesn't specify. However, the hypothesis says "точка лежит на этом отрезке", so we need
    # point ON the edge, but algorithm fails to detect it.
    
    # Correction: construction must be: point lies ON the degenerate polygon edge (i.e., on the line segment),
    # but due to bug in edge-check condition, it's not detected.
    # The condition mentioned: `if (p1.y == p.y && p2.y == p.y && min(p1.x, p2.x) <= p.x && p.x <= max(p1.x, p2.x))`
    # This requires BOTH p1.y == p.y AND p2.y == p.y. If polygon is horizontal (all y=c), and point has y=c,
    # then for any edge, p1.y == p2.y == c == p.y, so this condition SHOULD catch it.
    # Unless... the polygon is not simple? Or the edge is not between two consecutive vertices that span the point?
    
    # Let's re-interpret: maybe the polygon is degenerate but not collinear in input order?
    # No, "все вершины лежат на одной прямой".
    
    # Alternative: the bug is in the ray-casting algorithm's edge condition.
    # Standard ray casting: for each edge (p1, p2), check if (p1.y <= p.y < p2.y) or (p2.y <= p.y < p1.y)
    # This excludes horizontal edges (p1.y == p2.y) entirely.
    # So if point lies on a horizontal edge, it's not detected by the edge condition, and ray count is even (0),
    # so algorithm returns "outside".
    
    # Therefore: polygon is degenerate (collinear), point lies ON one of its edges (horizontal),
    # but algorithm doesn't detect it as on boundary, and ray count = 0 (even) -> outputs "NO"
    # while correct answer should be "YES" (if boundary counts as inside) or maybe problem considers
    # boundary as inside? The problem says "находится внутри", but in many contexts boundary is included.
    # However, standard computational geometry often distinguishes "inside" (interior) and "on boundary".
    # But the problem likely expects "YES" for points on boundary (common in such problems).
    
    # So construction:
    # - Polygon: 3+ collinear points on horizontal line y = c, forming a "degenerate polygon"
    # - Point: lies on one of the edges (i.e., on the segment between two consecutive vertices)
    # - Since edge is horizontal, ray-casting misses it, and returns even count -> "NO"
    
    # Let's build:
    # Vertices: (0,0), (10,0), (5,0) — but this is not a simple polygon (self-intersecting or degenerate)
    # Better: (0,0), (10,0), (10,0), (5,0) — no, vertices should be distinct? Problem doesn't say.
    # Actually, for a polygon to be valid, vertices should be distinct and non-collinear? 
    # But problem says "многоугольник", and degenerate cases are allowed per hypothesis.
    
    # Let's use: (0,0), (10,0), (5,0) — but this is not a closed polygon properly.
    # Standard: polygon is closed, so last vertex connects to first.
    # With vertices A(0,0), B(10,0), C(5,0): edges AB, BC, CA.
    # Edge AB: from (0,0) to (10,0) — horizontal
    # Edge BC: from (10,0) to (5,0) — horizontal
    # Edge CA: from (5,0) to (0,0) — horizontal
    
    # Point: (5,0) — but this is a vertex, and the bug description says "не совпадает с вершинами"
    # So pick point (7.5, 0) — but coordinates must be integer! Problem says "координаты целые"
    
    # Ah, critical: all coordinates are integers. So point must have integer coordinates.
    # On horizontal edge from (0,0) to (10,0), integer points are (0,0), (1,0), ..., (10,0).
    # But vertices are at integer positions, so any integer point on edge is either a vertex or between vertices.
    # Between (0,0) and (10,0), integer points are vertices only if step=1? No: (1,0), (2,0), etc. are not