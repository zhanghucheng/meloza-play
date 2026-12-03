"""Independent uniqueness verification tests for SunMoon (Tango) puzzles."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine.sunmoon import generate_sunmoon_catalog, solve_sunmoon_count


def main() -> None:
    cat = generate_sunmoon_catalog(30)
    assert len(cat) == 30
    for p in cat:
        n = p["size"]
        givens = {(g["r"], g["c"]): g["v"] for g in p["givens"]}
        h_signs = {(s["r"], s["c"]): s["s"] for s in p["hSigns"]}
        v_signs = {(s["r"], s["c"]): s["s"] for s in p["vSigns"]}
        sols = solve_sunmoon_count(n, givens, h_signs, v_signs, limit=2)
        assert len(sols) == 1, f"{p['id']} has {len(sols)} solutions"
        sol = sols[0]
        assert sol == p["solution"]
        half = n // 2
        # Verify row/col balance & no 3-in-a-row
        for r in range(n):
            assert sum(sol[r]) == half
            for c in range(n - 2):
                assert not (sol[r][c] == sol[r][c + 1] == sol[r][c + 2])
        for c in range(n):
            col = [sol[r][c] for r in range(n)]
            assert sum(col) == half
            for r in range(n - 2):
                assert not (col[r] == col[r + 1] == col[r + 2])
        # Verify edge signs
        for (r, c), s in h_signs.items():
            assert (sol[r][c] == sol[r][c + 1]) == (s == "=")
        for (r, c), s in v_signs.items():
            assert (sol[r][c] == sol[r + 1][c]) == (s == "=")
    print("PASS: All 30 SunMoon (Tango) puzzles (6x6 Easy/Classic + 8x8 Master) verified 100% unique!")


if __name__ == "__main__":
    main()
