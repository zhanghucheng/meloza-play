"""
SunMoon (Tango / Binairo+ Balance Logic) Puzzle Generator & Exact Solver.

Rules on an N×N grid (N even, e.g. 6 or 8):
1. Every cell is either Sun (1) or Moon (0).
2. Each row and column has exactly N/2 Suns and N/2 Moons.
3. No 3 consecutive identical symbols horizontally or vertically.
4. Adjacent edge constraints: '=' means same symbol, 'x' means opposite symbols.

Every generated puzzle is strictly verified by an exact constraint-propagation +
backtracking solver to guarantee EXACTLY ONE unique solution.
"""
from __future__ import annotations
import json
import random
from typing import Any, Dict, List, Optional, Tuple


def _valid_lines(n: int) -> List[Tuple[int, ...]]:
    """Precompute all valid length-n binary lines with n/2 ones and no 3-in-a-row."""
    half = n // 2
    out: List[Tuple[int, ...]] = []

    def rec(cur: List[int], ones: int, zeros: int) -> None:
        if len(cur) == n:
            out.append(tuple(cur))
            return
        for val in (0, 1):
            if val == 1 and ones >= half:
                continue
            if val == 0 and zeros >= half:
                continue
            if len(cur) >= 2 and cur[-1] == val and cur[-2] == val:
                continue
            cur.append(val)
            rec(cur, ones + (1 if val == 1 else 0), zeros + (1 if val == 0 else 0))
            cur.pop()

    rec([], 0, 0)
    return out


_LINE_CACHE: Dict[int, List[Tuple[int, ...]]] = {}


def get_valid_lines(n: int) -> List[Tuple[int, ...]]:
    if n not in _LINE_CACHE:
        _LINE_CACHE[n] = _valid_lines(n)
    return _LINE_CACHE[n]


def _generate_complete_board(n: int, rng: random.Random) -> List[List[int]]:
    """Backtrack a random valid complete N×N SunMoon grid."""
    lines = list(get_valid_lines(n))
    half = n // 2
    board: List[List[int]] = []
    col_ones = [0] * n
    col_zeros = [0] * n

    def rec(r: int) -> bool:
        if r == n:
            return True
        cands = list(lines)
        rng.shuffle(cands)
        rem_rows = n - r
        for line in cands:
            ok = True
            for c in range(n):
                v = line[c]
                no = col_ones[c] + (1 if v == 1 else 0)
                nz = col_zeros[c] + (1 if v == 0 else 0)
                if no > half or nz > half:
                    ok = False
                    break
                if r >= 2 and board[r - 1][c] == v and board[r - 2][c] == v:
                    ok = False
                    break
                # Feasibility check
                if half - no > rem_rows - 1 or half - nz > rem_rows - 1:
                    ok = False
                    break
            if not ok:
                continue
            board.append(list(line))
            for c in range(n):
                if line[c] == 1:
                    col_ones[c] += 1
                else:
                    col_zeros[c] += 1
            if rec(r + 1):
                return True
            board.pop()
            for c in range(n):
                if line[c] == 1:
                    col_ones[c] -= 1
                else:
                    col_zeros[c] -= 1
        return False

    assert rec(0), f"Failed to generate complete SunMoon board for n={n}"
    return board


def solve_sunmoon_count(
    n: int,
    givens: Dict[Tuple[int, int], int],
    h_signs: Dict[Tuple[int, int], str],
    v_signs: Dict[Tuple[int, int], str],
    limit: int = 2,
) -> List[List[List[int]]]:
    """Exact propagation + MRV backtracking solver for SunMoon. Returns up to `limit` solutions."""
    half = n // 2
    grid = [[-1] * n for _ in range(n)]
    for (r, c), v in givens.items():
        grid[r][c] = v

    # Build adjacency constraint list per cell
    adj: List[List[List[Tuple[int, int, str]]]] = [[[] for _ in range(n)] for _ in range(n)]
    for (r, c), s in h_signs.items():
        adj[r][c].append((r, c + 1, s))
        adj[r][c + 1].append((r, c, s))
    for (r, c), s in v_signs.items():
        adj[r][c].append((r + 1, c, s))
        adj[r + 1][c].append((r, c, s))

    solutions: List[List[List[int]]] = []

    def assign(g: List[List[int]], r: int, c: int, val: int) -> bool:
        if g[r][c] != -1:
            return g[r][c] == val
        g[r][c] = val
        stack = [(r, c)]
        while stack:
            cr, cc = stack.pop()
            cv = g[cr][cc]

            # 1. Edge signs
            for nr, nc, s in adj[cr][cc]:
                need = cv if s == "=" else (1 - cv)
                if g[nr][nc] == -1:
                    g[nr][nc] = need
                    stack.append((nr, nc))
                elif g[nr][nc] != need:
                    return False

            # 2. Row triple & balance checks
            row = g[cr]
            ones = row.count(1)
            zeros = row.count(0)
            if ones > half or zeros > half:
                return False
            for k in range(n - 2):
                a, b, d = row[k], row[k + 1], row[k + 2]
                if a != -1 and a == b and b == d:
                    return False
                if a != -1 and a == b and d == -1:
                    g[cr][k + 2] = 1 - a
                    stack.append((cr, k + 2))
                elif b != -1 and b == d and a == -1:
                    g[cr][k] = 1 - b
                    stack.append((cr, k))
                elif a != -1 and a == d and b == -1:
                    g[cr][k + 1] = 1 - a
                    stack.append((cr, k + 1))
            if ones == half:
                for k in range(n):
                    if g[cr][k] == -1:
                        g[cr][k] = 0
                        stack.append((cr, k))
            elif zeros == half:
                for k in range(n):
                    if g[cr][k] == -1:
                        g[cr][k] = 1
                        stack.append((cr, k))

            # 3. Col triple & balance checks
            col = [g[rr][cc] for rr in range(n)]
            cones = col.count(1)
            czeros = col.count(0)
            if cones > half or czeros > half:
                return False
            for k in range(n - 2):
                a, b, d = g[k][cc], g[k + 1][cc], g[k + 2][cc]
                if a != -1 and a == b and b == d:
                    return False
                if a != -1 and a == b and d == -1:
                    g[k + 2][cc] = 1 - a
                    stack.append((k + 2, cc))
                elif b != -1 and b == d and a == -1:
                    g[k][cc] = 1 - b
                    stack.append((k, cc))
                elif a != -1 and a == d and b == -1:
                    g[k + 1][cc] = 1 - a
                    stack.append((k + 1, cc))
            if cones == half:
                for k in range(n):
                    if g[k][cc] == -1:
                        g[k][cc] = 0
                        stack.append((k, cc))
            elif czeros == half:
                for k in range(n):
                    if g[k][cc] == -1:
                        g[k][cc] = 1
                        stack.append((k, cc))
        return True

    # Initial propagation from all givens
    init_g = [[-1] * n for _ in range(n)]
    for (r, c), v in givens.items():
        if not assign(init_g, r, c, v):
            return []

    def search(g: List[List[int]]) -> None:
        if len(solutions) >= limit:
            return
        # Pick unassigned cell with most constrained row/col + adjacent signs
        best_cell: Optional[Tuple[int, int]] = None
        best_score = -1
        for r in range(n):
            row_filled = sum(1 for x in g[r] if x != -1)
            for c in range(n):
                if g[r][c] == -1:
                    col_filled = sum(1 for rr in range(n) if g[rr][c] != -1)
                    sc = row_filled + col_filled + len(adj[r][c]) * 3
                    if sc > best_score:
                        best_score = sc
                        best_cell = (r, c)
        if best_cell is None:
            solutions.append([row[:] for row in g])
            return
        br, bc = best_cell
        for val in (0, 1):
            ng = [row[:] for row in g]
            if assign(ng, br, bc, val):
                search(ng)
                if len(solutions) >= limit:
                    return

    search(init_g)
    return solutions


def generate_sunmoon_puzzle(puzzle_num: int, size: int = 6, difficulty: str = "easy", seed: Optional[int] = None) -> Dict[str, Any]:
    """Generate a SunMoon (Tango) puzzle with strictly verified unique solution."""
    rng = random.Random(seed if seed is not None else 90000 + puzzle_num * 6151 + size * 97)

    for _ in range(120):
        sol = _generate_complete_board(size, rng)

        # Build pool of clues: pre-filled cells + '=' and 'x' edge signs
        all_cells = [(r, c) for r in range(size) for c in range(size)]
        all_h = [(r, c) for r in range(size) for c in range(size - 1)]
        all_v = [(r, c) for r in range(size - 1) for c in range(size)]
        rng.shuffle(all_cells)
        rng.shuffle(all_h)
        rng.shuffle(all_v)

        # Seed initial clue set balanced between givens and =/x signs (like LinkedIn Tango!)
        if size == 6 and difficulty == "easy":
            n_given, n_h, n_v = 10, 6, 6
        elif size == 6:
            n_given, n_h, n_v = 7, 7, 7
        else:
            n_given, n_h, n_v = 13, 10, 10

        givens: Dict[Tuple[int, int], int] = {
            (r, c): sol[r][c] for (r, c) in all_cells[:n_given]
        }
        h_signs: Dict[Tuple[int, int], str] = {
            (r, c): ("=" if sol[r][c] == sol[r][c + 1] else "x") for (r, c) in all_h[:n_h]
        }
        v_signs: Dict[Tuple[int, int], str] = {
            (r, c): ("=" if sol[r][c] == sol[r + 1][c] else "x") for (r, c) in all_v[:n_v]
        }

        # Add targeted clues until unique
        extra_cells = all_cells[n_given:]
        extra_h = all_h[n_h:]
        extra_v = all_v[n_v:]

        sols = solve_sunmoon_count(size, givens, h_signs, v_signs, limit=2)
        while len(sols) > 1:
            alt = sols[1] if sols[0] == sol else sols[0]
            # Find a cell where alt differs from sol
            diffs = [(r, c) for r in range(size) for c in range(size) if alt[r][c] != sol[r][c]]
            rng.shuffle(diffs)
            added = False
            # Prefer adding an edge sign that breaks alt before adding a raw given
            for (r, c) in diffs:
                if c + 1 < size and (r, c) not in h_signs and (alt[r][c] == alt[r][c + 1]) != (sol[r][c] == sol[r][c + 1]):
                    h_signs[(r, c)] = "=" if sol[r][c] == sol[r][c + 1] else "x"
                    added = True
                    break
                if r + 1 < size and (r, c) not in v_signs and (alt[r][c] == alt[r + 1][c]) != (sol[r][c] == sol[r + 1][c]):
                    v_signs[(r, c)] = "=" if sol[r][c] == sol[r + 1][c] else "x"
                    added = True
                    break
            if not added and diffs:
                r, c = diffs[0]
                givens[(r, c)] = sol[r][c]
            sols = solve_sunmoon_count(size, givens, h_signs, v_signs, limit=2)

        if len(sols) != 1 or sols[0] != sol:
            continue

        # Minimize clues to create clean, satisfying deduction (keep slightly more for easy)
        min_givens = 6 if (size == 6 and difficulty == "easy") else (4 if size == 6 else 8)
        min_signs = 5 if size == 6 else 9

        # Try pruning redundant givens
        g_keys = list(givens.keys())
        rng.shuffle(g_keys)
        for k in g_keys:
            if len(givens) <= min_givens:
                break
            v = givens.pop(k)
            if len(solve_sunmoon_count(size, givens, h_signs, v_signs, limit=2)) != 1:
                givens[k] = v

        # Try pruning redundant signs
        s_items = [("h", k) for k in h_signs] + [("v", k) for k in v_signs]
        rng.shuffle(s_items)
        for kind, k in s_items:
            if len(h_signs) + len(v_signs) <= min_signs:
                break
            if kind == "h":
                sv = h_signs.pop(k)
                if len(solve_sunmoon_count(size, givens, h_signs, v_signs, limit=2)) != 1:
                    h_signs[k] = sv
            else:
                sv = v_signs.pop(k)
                if len(solve_sunmoon_count(size, givens, h_signs, v_signs, limit=2)) != 1:
                    v_signs[k] = sv

        # Final verification
        final_sols = solve_sunmoon_count(size, givens, h_signs, v_signs, limit=2)
        if len(final_sols) == 1 and final_sols[0] == sol:
            return {
                "id": f"sunmoon-{puzzle_num:03d}",
                "puzzleNumber": puzzle_num,
                "slug": f"sunmoon-{puzzle_num:02d}-{size}x{size}-{difficulty}",
                "title": f"SunMoon #{puzzle_num:02d} ({size}×{size} {difficulty.title()})",
                "size": size,
                "difficulty": difficulty,
                "givens": [{"r": r, "c": c, "v": v} for (r, c), v in sorted(givens.items())],
                "hSigns": [{"r": r, "c": c, "s": s} for (r, c), s in sorted(h_signs.items())],
                "vSigns": [{"r": r, "c": c, "s": s} for (r, c), s in sorted(v_signs.items())],
                "solution": sol,
                "verifiedUnique": True,
            }

    raise RuntimeError(f"Failed to generate unique SunMoon #{puzzle_num}")


def generate_sunmoon_catalog(count: int = 30) -> List[Dict[str, Any]]:
    puzzles: List[Dict[str, Any]] = []
    # 12 Easy 6x6, 12 Classic 6x6, 6 Master 8x8
    specs = [(6, "easy")] * 12 + [(6, "classic")] * 12 + [(8, "master")] * 6
    for idx, (sz, diff) in enumerate(specs[:count], start=1):
        puzzles.append(generate_sunmoon_puzzle(idx, size=sz, difficulty=diff))
    return puzzles


if __name__ == "__main__":
    cat = generate_sunmoon_catalog(30)
    print(json.dumps({
        "ok": True,
        "count": len(cat),
        "sample": {k: cat[0][k] for k in ("id", "title", "size", "difficulty", "verifiedUnique")},
    }, indent=2))
