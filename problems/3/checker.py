from __future__ import annotations


def _costs(output: str, blocks: int) -> list[int] | None:
    """Read the declared action count of every block and require no tail."""
    lines = output.splitlines()
    pos = 0
    costs = []
    for _ in range(blocks):
        if pos >= len(lines):
            return None
        try:
            cost = int(lines[pos])
        except ValueError:
            return None
        if cost < 0:
            return None
        pos += 1
        if pos + cost > len(lines):
            return None
        pos += cost
        costs.append(cost)
    return costs if pos == len(lines) else None


def _apply_alt(filenames: list[str], current: int, prefix: str) -> int:
    """Apply one completed Alt sequence according to the statement."""
    for step in range(len(filenames)):
        candidate = (current + step) % len(filenames)
        if filenames[candidate].startswith(prefix):
            return candidate
    return current


def check(inp: str, out: str, ref: str) -> bool:
    """Accept exactly a valid *optimal* sequence of actions.

    The reference solution can choose a different optimal path, therefore its
    actions must not be compared verbatim. Its per-block action counts are
    nevertheless the optimum demanded by the task and are safe to use as the
    objective value.
    """
    lines = inp.strip().splitlines()
    pos = 0
    try:
        n = int(lines[pos]); pos += 1
        filenames = lines[pos:pos + n]; pos += n
        k = int(lines[pos]); pos += 1
        targets = [int(value) - 1 for value in lines[pos].split()]
    except (IndexError, ValueError):
        return False
    if len(filenames) != n or len(targets) != k:
        return False

    optimal = _costs(ref, k)
    if optimal is None:
        return False

    out_lines = out.splitlines()
    out_pos = 0
    current = 0

    for block, target in enumerate(targets):
        if out_pos >= len(out_lines):
            return False
        try:
            length = int(out_lines[out_pos])
        except ValueError:
            return False
        out_pos += 1
        if length < 0 or length != optimal[block] or out_pos + length > len(out_lines):
            return False
        actions = out_lines[out_pos:out_pos + length]
        out_pos += length

        alt_active = False
        prefix = ""
        for action in actions:
            if action == "Alt":
                if alt_active:
                    # A second Alt may begin a new sequence only after at
                    # least one typed letter completed the previous one.
                    if not prefix:
                        return False
                    current = _apply_alt(filenames, current, prefix)
                    prefix = ""
                else:
                    alt_active = True
            elif len(action) == 1 and "a" <= action <= "z":
                if not alt_active:
                    return False
                prefix += action
            elif action == "down" or action == "up":
                if alt_active:
                    current = _apply_alt(filenames, current, prefix)
                    alt_active = False
                    prefix = ""
                current = (current + (1 if action == "down" else -1)) % n
            else:
                return False

        if alt_active:
            current = _apply_alt(filenames, current, prefix)
        if current != target:
            return False

    return out_pos == len(out_lines)
