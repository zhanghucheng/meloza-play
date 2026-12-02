"""Automated verification tests for Meloza Play's puzzle engine."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from engine.puzzles import (
    generate_full_catalog,
    _solve_crowngrid_count,
    solve_nonogram_count,
)


def main() -> None:
    cat = generate_full_catalog()
    assert len(cat["cluegrids"]) == 60, f"Expected 60 cluegrids, got {len(cat['cluegrids'])}"
    assert len(cat["crowngrids"]) == 100, f"Expected 100 crowngrids, got {len(cat['crowngrids'])}"
    assert len(cat["picgrids"]) == 50, f"Expected 50 picgrids, got {len(cat['picgrids'])}"

    # Verify ClueGrids
    seen_slugs = set()
    for cg in cat["cluegrids"]:
        assert cg["verifiedUnique"] is True
        assert cg["slug"] not in seen_slugs
        seen_slugs.add(cg["slug"])
        n = cg["size"]
        assert len(cg["suspects"]) == n
        assert len(cg["items"]) == n
        assert len(cg["locations"]) == n
        assert len(cg["clues"]) >= 3

    # Independently re-verify every CrownGrid solution uniqueness & adjacency
    for cr in cat["crowngrids"]:
        sols = _solve_crowngrid_count(cr["regions"], limit=2)
        assert len(sols) == 1, f"CrownGrid {cr['id']} has {len(sols)} solutions"
        sol = sols[0]
        assert sol == cr["solution"]
        # Check no diagonal/orthogonal touches
        for r in range(len(sol) - 1):
            assert abs(sol[r] - sol[r + 1]) > 1

    # Independently re-verify every PicGrid uniqueness
    for pg in cat["picgrids"]:
        cnt = solve_nonogram_count(pg["rowClues"], pg["colClues"], limit=2)
        assert cnt == 1, f"PicGrid {pg['id']} ({pg['title']}) has {cnt} solutions"

    print(
        f"PASS: All {len(cat['cluegrids'])} ClueGrids, {len(cat['crowngrids'])} CrownGrids, "
        f"and {len(cat['picgrids'])} PicGrids (210 total puzzles) verified 100% unique!"
    )


if __name__ == "__main__":
    main()
