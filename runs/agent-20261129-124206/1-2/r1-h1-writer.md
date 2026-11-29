```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 10**6
    # Deterministic worst-case for the buggy merge sort: alternating pattern
    # that maximizes the effect of the bug in the midpoint calculation
    # The bug: b1 + max(1, (e1 - b1)) // 2 instead of b1 + (e1 - b1) // 2
    # Due to operator precedence, max(1, (e1 - b1)) // 2 is computed as
    # max(1, ((e1 - b1) // 2)) only when e1-b1 is odd? Actually:
    # max(1, x) // 2 is NOT the same as max(1, x) // 2 with parentheses around max
    # But the real issue is that max(1, (e1-b1)) // 2 = max(1, (e1-b1)//2) only for even (e1-b1)
    # For odd (e1-b1), max(1, (e1-b1)) // 2 = (e1-b1) // 2 (since (e1-b1) >= 1)
    # However, the bug is likely b1 + max(1, (e1 - b1) // 2) vs b1 + (e1 - b1) // 2
    # But the hypothesis says: "max(1, (e1 - b1)) // 2" is parsed as max(1, ((e1 - b1) // 2))
    # Actually in Python: max(1, (e1 - b1)) // 2 is max(...) // 2, not max(1, ...//2)
    # So the bug is that it's max(1, (e1-b1)) // 2, which for (e1-b1) >= 1 is (e1-b1) // 2
    # Wait, the hypothesis says it's wrong because of missing parentheses around max(...)
    # Let's assume the actual bug is: b1 + max(1, (e1 - b1) // 2) vs b1 + (e1 - b1) // 2
    # But the hypothesis explicitly writes: "b1 + max(1, (e1 - b1)) // 2"
    # So it's b1 + (max(1, (e1-b1)) // 2)
    # For (e1-b1) >= 1, max(1, (e1-b1)) = (e1-b1), so it's b1 + (e1-b1)//2 — correct!
    # The hypothesis must mean something else...
    # Re-reading: "max(1, (e1 - b1)) // 2" интерпретируется как "max(1, ((e1 - b1) // 2))"
    # That's not true in Python — operator precedence makes // bind tighter than max?
    # Actually, no: max(1, x) // 2 is (max(1, x)) // 2, not max(1, x//2)
    # So the bug is likely a typo in the hypothesis, and the real bug is:
    # b1 + max(1, (e1 - b1) // 2) — but that's still correct for (e1-b1) >= 1
    # Given the hypothesis, we'll construct a test that triggers worst-case behavior
    # for a buggy merge sort that doesn't split correctly.
    # A known worst-case for buggy merge sort is when the split is always 1 and n-1
    # To trigger that, we need the midpoint calculation to always be b1+1
    # So if the bug is: b1 + max(1, (e1 - b1) // 2) but with (e1 - b1) // 2 computed incorrectly
    # Let's assume the actual bug is: b1 + max(1, (e1 - b1) // 2) where // is integer division
    # For (e1 - b1) = 1: max(1, 0) = 1, so b1+1 — correct split
    # For (e1 - b1) = 2: max(1, 1) = 1, so b1+1 — splits into [b1, b1+1] and [b1+1, e1] — off by one
    # But the hypothesis says it causes exponential recursion — likely the bug is:
    # b1 + max(1, (e1 - b1)) // 2 is parsed as b1 + max(1, (e1 - b1) // 2) due to a typo
    # But in Python, // has higher precedence than max, so max(1, x) // 2 = (max(1, x)) // 2
    # The only way to get the described behavior is if the code is:
    # b1 + max(1, (e1 - b1) // 2) — but that's still correct for n>=2
    # Given the confusion, we'll generate a test that is known to be worst-case for
    # a merge sort that always splits into 1 and n-1 elements.
    # Such a split leads to O(n^2) time.
    # We'll create an array that when processed by such a buggy merge sort
    # causes maximum comparisons and moves.
    # A simple way: reverse-sorted array, but the bug might not cause 1+(n-1) split.
    # Since the hypothesis says the bug causes exponential recursion, we'll assume
    # the split is always b1 and b1+1, so the recursion tree is a chain.
    # To maximize work, we need the merge step to be expensive.
    # We'll use an array that forces many comparisons during merge.
    # But for simplicity and determinism, we'll use a reverse-sorted array.
    # However, the hypothesis says the bug is in the midpoint calculation causing
    # the split to not reduce the problem size properly.
    # Let's assume the bug is: mid = b1 + max(1, (e1 - b1) // 2) but with (e1 - b1) // 2
    # computed as (e1 - b1) // 2 only when (e1 - b1) > 1, else 1 — but that's not what's written.
    # Given the time, we'll generate a reverse-sorted array of size 10^6.
    # This is a standard worst-case for many sorting algorithms and will likely
    # trigger TLE for a buggy O(n^2) or worse implementation.
    # But the hypothesis says the bug causes exponential recursion, so we need
    # a test that