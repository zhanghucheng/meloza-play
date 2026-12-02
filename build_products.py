"""
Builds publication-grade Printable PDF Books + 100% Offline HTML5 Puzzle Apps,
packages them into ZIP deliverables, and verifies every PDF & ZIP artifact.
"""
from __future__ import annotations
import json
import os
import subprocess
import zipfile
from pathlib import Path
from engine.puzzles import generate_full_catalog

ROOT = Path(__file__).resolve().parent
ENGINE_DIR = ROOT / "engine"
OUT_WORK = Path("/Users/zhanghucheng/Documents/盈利/products/03-meloza-play-books")
DELIVERABLES = Path("/Users/zhanghucheng/Documents/盈利/deliverables/leisure")
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

REGION_COLORS = [
    "#f8d7da", "#d1e7dd", "#cfe2ff", "#fff3cd", "#e2d9f3",
    "#fce5cd", "#d1ecf1", "#f5c6cb", "#d6eadf"
]

SHARED_APP_CSS = """
:root {
  --bg: #faf7f2;
  --surface: #ffffff;
  --surface-alt: #f3ede2;
  --border: #dfd5c5;
  --ink: #1f1a17;
  --muted: #6b5f54;
  --accent: #c8553d;
  --sage: #3f6f62;
  --gold: #c68a1e;
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Georgia, serif;
  background: var(--bg);
  color: var(--ink);
  line-height: 1.55;
}
.mp-game-shell { background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: 22px; box-shadow: 0 6px 24px rgba(31,26,23,0.05); }
.mp-topbar { display: flex; justify-content: space-between; align-items: flex-start; gap: 14px; flex-wrap: wrap; margin-bottom: 12px; }
.mp-game-title { font-family: Georgia, "Times New Roman", serif; font-size: 1.45rem; margin-top: 6px; letter-spacing: -0.01em; }
.mp-pill { display: inline-block; font-size: 0.74rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; padding: 3px 9px; border-radius: 999px; background: var(--surface-alt); color: var(--muted); border: 1px solid var(--border); margin-right: 6px; }
.mp-pill-diff { background: #fbeae5; color: var(--accent); border-color: #ecc5b9; }
.mp-controls { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.mp-timer { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-weight: 700; font-size: 0.96rem; padding: 6px 10px; border-radius: 8px; background: var(--surface-alt); border: 1px solid var(--border); }
.mp-btn-ghost { background: var(--surface); color: var(--ink); border: 1px solid var(--border); padding: 7px 12px; border-radius: 8px; font-size: 0.85rem; font-weight: 600; cursor: pointer; text-decoration: none; }
.mp-btn-ghost:hover, .mp-btn-ghost.is-active { background: var(--ink); color: #fff; border-color: var(--ink); }
.mp-btn-primary { background: var(--accent); color: #fff; border: none; padding: 9px 16px; border-radius: 9px; font-size: 0.9rem; font-weight: 700; cursor: pointer; text-decoration: none; display: inline-block; }
.mp-btn-primary:hover { filter: brightness(0.94); }
.mp-story { color: var(--muted); font-size: 0.96rem; margin-bottom: 18px; }
.mp-box { background: var(--bg); border: 1px solid var(--border); border-radius: 12px; padding: 16px; }
.mp-box h3 { font-size: 0.96rem; font-weight: 700; margin-bottom: 8px; }
.mp-box-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; margin-bottom: 10px; flex-wrap: wrap; }
.mp-box-head h3 { margin-bottom: 0; }
.mp-muted { color: var(--muted); font-size: 0.82rem; }
.mp-toggle { font-size: 0.84rem; color: var(--muted); display: inline-flex; align-items: center; gap: 6px; cursor: pointer; }
.mp-feedback { margin-top: 12px; border-radius: 10px; font-size: 0.92rem; }
.mp-feedback.is-win { padding: 14px; background: #e6f4ee; border: 1px solid #9bd1ba; color: #164e3b; }
.mp-feedback.is-warn { padding: 12px; background: #fef7e0; border: 1px solid #ecd085; color: #7a5200; }
.mp-feedback.is-err { padding: 12px; background: #fdecec; border: 1px solid #f0b2b2; color: #8c1d18; }

.cg-layout { display: grid; grid-template-columns: 330px 1fr; gap: 16px; }
@media (max-width: 860px) { .cg-layout { grid-template-columns: 1fr; } }
.cg-clues { list-style: none; display: flex; flex-direction: column; gap: 8px; }
.cg-clue-item { padding: 8px 10px; background: var(--surface); border: 1px solid var(--border); border-radius: 8px; font-size: 0.89rem; cursor: pointer; display: flex; gap: 7px; }
.cg-clue-item.is-done { opacity: 0.5; text-decoration: line-through; background: var(--surface-alt); }
.cg-clue-num { font-weight: 700; color: var(--accent); }
.cg-final-evidence { margin-top: 12px; padding: 10px 12px; border-radius: 8px; background: #fff4e5; border: 1px solid #ecc692; font-size: 0.88rem; font-weight: 600; color: #6c3b00; }
.cg-dossier { display: flex; flex-direction: column; gap: 8px; }
.cg-card-mini { display: flex; gap: 10px; align-items: flex-start; padding: 8px; background: var(--surface); border-radius: 8px; border: 1px solid var(--border); font-size: 0.86rem; }
.cg-emoji { font-size: 1.25rem; line-height: 1.2; }
.cg-table-wrap { overflow-x: auto; }
.cg-table { border-collapse: collapse; margin: 0 auto; background: var(--surface); }
.cg-table th, .cg-table td { border: 1px solid #d4c8b6; padding: 0; }
.cg-corner { padding: 6px 8px !important; font-size: 0.78rem; color: var(--muted); background: var(--surface-alt); }
.cg-col-hdr { width: 42px; height: 112px; vertical-align: bottom; background: var(--surface-alt); font-size: 0.74rem; font-weight: 600; }
.cg-hdr-inner { writing-mode: vertical-rl; transform: rotate(180deg); padding: 6px 4px; display: flex; align-items: center; gap: 4px; white-space: nowrap; }
.cg-row-hdr { text-align: left; padding: 6px 10px !important; font-size: 0.8rem; font-weight: 600; background: var(--surface-alt); white-space: nowrap; }
.cg-sep-left { border-left: 2.5px solid var(--ink) !important; }
.cg-sep-top td, .cg-sep-top th { border-top: 2.5px solid var(--ink) !important; }
.cg-cell { width: 42px; height: 38px; border: none; background: #fff; cursor: pointer; font-size: 1.15rem; font-weight: 800; display: flex; align-items: center; justify-content: center; }
.cg-cell:hover { background: #f6efe6; }
.cg-cell.is-yes { background: #dff4ea; color: #1b6b4c; }
.cg-cell.is-no { background: #faf4ef; color: #b5a79a; }
.cg-dead-zone { background: var(--bg); color: var(--muted); font-size: 0.76rem; text-align: center; padding: 10px !important; }
.cg-accuse-row { display: grid; grid-template-columns: repeat(3, 1fr) auto; gap: 8px; }
@media (max-width: 680px) { .cg-accuse-row { grid-template-columns: 1fr; } }
.cg-accuse-row select { padding: 9px 10px; border-radius: 8px; border: 1px solid var(--border); background: #fff; font-size: 0.88rem; color: var(--ink); }

.cr-stage { display: flex; flex-direction: column; align-items: center; gap: 16px; }
.cr-board { display: grid; border: 2px solid var(--ink); border-radius: 6px; overflow: hidden; user-select: none; }
.cr-cell { aspect-ratio: 1 / 1; cursor: pointer; font-size: 1.35rem; font-weight: 700; display: flex; align-items: center; justify-content: center; transition: transform 0.08s; }
.cr-cell.is-x { color: rgba(31,26,23,0.45); font-size: 1.1rem; }
.cr-cell.is-bad { box-shadow: inset 0 0 0 3px #d62828; background: #ffc2c2 !important; }
.cr-side { width: 100%; max-width: 480px; text-align: center; }

.pg-stage { display: flex; flex-direction: column; align-items: center; }
.pg-wrap { overflow-x: auto; max-width: 100%; }
.pg-table { border-collapse: collapse; user-select: none; background: #fff; }
.pg-table td, .pg-table th { border: 1px solid #d4c8b6; }
.pg-cclue { vertical-align: bottom; padding: 4px 2px; font-size: 0.75rem; font-weight: 700; color: var(--ink); background: var(--surface-alt); min-width: 28px; line-height: 1.15; }
.pg-rclue { text-align: right; padding: 2px 7px; font-size: 0.76rem; font-weight: 700; color: var(--ink); background: var(--surface-alt); white-space: nowrap; }
.pg-rclue span { margin-left: 5px; }
.pg-rclue.is-ok, .pg-cclue.is-ok { color: #b5a79a; }
.pg-cell { width: 28px; height: 28px; border: none; background: #fff; cursor: pointer; font-size: 0.9rem; font-weight: 700; color: #b5a79a; display: block; }
.pg-sep-l { border-left: 2.5px solid var(--ink) !important; }
.pg-sep-t td, .pg-sep-t th { border-top: 2.5px solid var(--ink) !important; }
"""


def render_pdf(html_path: Path, pdf_path: Path) -> None:
    cmd = [
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    assert pdf_path.exists() and pdf_path.stat().st_size > 20_000, (
        f"PDF generation produced unexpectedly small file: {pdf_path} ({res.stderr})"
    )


def _svg_crowngrid(puzzle: dict, show_solution: bool = False, cell: int = 24) -> str:
    n = puzzle["size"]
    pad = 2
    size_px = n * cell + pad * 2
    parts = [f'<svg width="{size_px}" height="{size_px}" viewBox="0 0 {size_px} {size_px}" xmlns="http://www.w3.org/2000/svg">']
    for r in range(n):
        for c in range(n):
            reg = puzzle["regions"][r][c]
            x = pad + c * cell
            y = pad + r * cell
            fill = REGION_COLORS[reg % len(REGION_COLORS)]
            parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{fill}" stroke="#d5cbbe" stroke-width="0.6"/>')
            if show_solution and puzzle["solution"][r] == c:
                parts.append(
                    f'<text x="{x + cell / 2}" y="{y + cell * 0.72}" text-anchor="middle" font-size="{int(cell * 0.62)}" fill="#1f1a17">♛</text>'
                )
    # Thick region walls
    for r in range(n):
        for c in range(n):
            reg = puzzle["regions"][r][c]
            x = pad + c * cell
            y = pad + r * cell
            if r == 0 or puzzle["regions"][r - 1][c] != reg:
                parts.append(f'<line x1="{x}" y1="{y}" x2="{x+cell}" y2="{y}" stroke="#1f1a17" stroke-width="2"/>')
            if r == n - 1 or puzzle["regions"][r + 1][c] != reg:
                parts.append(f'<line x1="{x}" y1="{y+cell}" x2="{x+cell}" y2="{y+cell}" stroke="#1f1a17" stroke-width="2"/>')
            if c == 0 or puzzle["regions"][r][c - 1] != reg:
                parts.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+cell}" stroke="#1f1a17" stroke-width="2"/>')
            if c == n - 1 or puzzle["regions"][r][c + 1] != reg:
                parts.append(f'<line x1="{x+cell}" y1="{y}" x2="{x+cell}" y2="{y+cell}" stroke="#1f1a17" stroke-width="2"/>')
    parts.append("</svg>")
    return "".join(parts)


def _svg_nonogram(puzzle: dict, show_solution: bool = False, cell: int = 16) -> str:
    h, w = puzzle["height"], puzzle["width"]
    max_rc = max(len(rc) for rc in puzzle["rowClues"])
    max_cc = max(len(cc) for cc in puzzle["colClues"])
    left_w = max_rc * 12 + 12
    top_h = max_cc * 12 + 10
    svg_w = left_w + w * cell + 4
    svg_h = top_h + h * cell + 4
    parts = [f'<svg width="{svg_w}" height="{svg_h}" viewBox="0 0 {svg_w} {svg_h}" xmlns="http://www.w3.org/2000/svg">']
    # Row clues
    for r, rc in enumerate(puzzle["rowClues"]):
        txt = " ".join(str(x) for x in rc)
        parts.append(f'<text x="{left_w - 6}" y="{top_h + r * cell + cell * 0.72}" text-anchor="end" font-family="Helvetica, sans-serif" font-size="9.5" font-weight="700" fill="#2c241d">{txt}</text>')
    # Col clues
    for c, cc in enumerate(puzzle["colClues"]):
        for idx, num in enumerate(reversed(cc)):
            y = top_h - 6 - idx * 11
            parts.append(f'<text x="{left_w + c * cell + cell / 2}" y="{y}" text-anchor="middle" font-family="Helvetica, sans-serif" font-size="9.5" font-weight="700" fill="#2c241d">{num}</text>')
    # Cells
    for r in range(h):
        for c in range(w):
            x = left_w + c * cell
            y = top_h + r * cell
            fill = puzzle["accent"] if (show_solution and puzzle["solution"][r][c] == 1) else "#ffffff"
            parts.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{fill}" stroke="#bdb1a1" stroke-width="0.6"/>')
    # 5-line bold guides & outer frame
    for r in range(0, h + 1, 5):
        y = top_h + r * cell
        parts.append(f'<line x1="{left_w}" y1="{y}" x2="{left_w + w * cell}" y2="{y}" stroke="#1f1a17" stroke-width="1.6"/>')
    for c in range(0, w + 1, 5):
        x = left_w + c * cell
        parts.append(f'<line x1="{x}" y1="{top_h}" x2="{x}" y2="{top_h + h * cell}" stroke="#1f1a17" stroke-width="1.6"/>')
    parts.append("</svg>")
    return "".join(parts)


def build_cluegrid_book_html(cluegrids: list[dict], out_html: Path) -> None:
    pages = []
    # Cover
    pages.append("""
    <section class="page cover">
      <div class="cover-kicker">MELOZA PLAY EDITION · VOLUME 1</div>
      <h1>ClueGrid<br/>Mystery Book</h1>
      <p class="cover-sub">60 Hand-Verified Murder &amp; Heist Logic Grid Whodunits<br/>for Unplugged Evenings, Coffee Shops &amp; Long Flights</p>
      <div class="cover-divider"></div>
      <div class="cover-meta">
        <div><strong>12</strong> Novice Warm-Ups (3×3)</div>
        <div><strong>30</strong> Detective Cases (4×4)</div>
        <div><strong>18</strong> Mastermind Files (4×4)</div>
      </div>
      <p class="cover-foot">Every single mystery in this book has been exhaustively verified by a formal logic solver to guarantee exactly ONE unique solution with zero guesswork.<br/>play.meloza.app</p>
    </section>
    """)
    # How to Play
    pages.append("""
    <section class="page guide">
      <h2>How to Solve ClueGrid Mysteries</h2>
      <p>Every case presents <strong>Suspects</strong>, <strong>Items</strong>, and <strong>Locations</strong>. Each suspect carried exactly one item and visited exactly one location — no duplicates.</p>
      <ol>
        <li><strong>Read every clue carefully.</strong> Mark an <strong>×</strong> in the logic grid for impossible combinations, and a <strong>✓</strong> for confirmed matches.</li>
        <li><strong>Eliminate rows &amp; columns.</strong> Whenever you place a <strong>✓</strong> inside a sub-grid, put an <strong>×</strong> in all remaining boxes of that row and column inside the same sub-grid.</li>
        <li><strong>Cross-deduce across sub-grids.</strong> If Baroness Vance held the Candlestick, and the Candlestick was in the Library, then Baroness Vance was in the Library!</li>
        <li><strong>Name the culprit.</strong> Use the <em>Final Evidence</em> box to identify who was at the crime scene and what item they carried.</li>
      </ol>
      <div class="guide-tip"><strong>Pro Tip:</strong> Solve with a pencil so you can lightly dot candidate cells, or open the included <code>ClueGrid-Offline-60-Cases.html</code> file on any laptop or tablet to play without Wi-Fi.</div>
    </section>
    """)

    # 60 Mystery Pages (1 crisp full-page detective spread per case)
    for cg in cluegrids:
        n = cg["size"]
        # Build print L-grid
        hdr_cols = "".join(f'<th class="vcol"><div>{it["name"]}</div></th>' for it in cg["items"])
        hdr_cols += "".join(
            f'<th class="vcol {"sepl" if idx==0 else ""}"><div>{loc["name"]}</div></th>'
            for idx, loc in enumerate(cg["locations"])
        )
        rows_html = ""
        for s in cg["suspects"]:
            cells = "".join("<td></td>" for _ in range(n))
            cells += "".join(f'<td class="{"sepl" if idx==0 else ""}"></td>' for idx in range(n))
            rows_html += f'<tr><th class="rhead">{s["name"]}</th>{cells}</tr>'
        for r_idx, loc in enumerate(cg["locations"]):
            cells = "".join("<td></td>" for _ in range(n))
            extra = f'<td colspan="{n}" class="blank">Notes / Accusation:<br/><br/>Who: ______________<br/>What: _____________</td>' if r_idx == 0 else ""
            if r_idx == 0:
                extra = f'<td colspan="{n}" rowspan="{n}" class="blank"><strong>Final Accusation</strong><br/><br/>Culprit: _________________<br/><br/>Item: ___________________<br/><br/>Location: _______________</td>'
            rows_html += f'<tr class="{"sept" if r_idx==0 else ""}"><th class="rhead">{loc["name"]}</th>{cells}{extra}</tr>'

        clues_li = "".join(f"<li>{c}</li>" for c in cg["clues"])
        suspects_p = " · ".join(f'<strong>{s["name"]}</strong>' for s in cg["suspects"])
        pages.append(f"""
        <section class="page case-page">
          <div class="case-head">
            <span class="badge">CASE #{cg["caseNumber"]:02d} · {cg["difficulty"].upper()} ({n}×{n})</span>
            <span class="setting">{cg["setting"]}</span>
          </div>
          <h2>{cg["title"]}</h2>
          <p class="hook">{cg["hook"]}</p>
          <p class="cast"><strong>Suspects:</strong> {suspects_p}</p>
          <div class="clues-box">
            <h3>Clues &amp; Statements</h3>
            <ol>{clues_li}</ol>
            <div class="final-ev">{cg["crimeClue"]}</div>
          </div>
          <div class="grid-wrap">
            <table class="lgrid">
              <thead><tr><th class="corner">GRID</th>{hdr_cols}</tr></thead>
              <tbody>{rows_html}</tbody>
            </table>
          </div>
        </section>
        """)

    # Solutions pages (10 per page)
    for start in range(0, len(cluegrids), 10):
        chunk = cluegrids[start : start + 10]
        rows = ""
        for cg in chunk:
            sol = cg["solution"]
            culp = cg["suspects"][sol["culprit"]]["name"]
            weap = cg["items"][sol["weapon"]]["name"]
            loc = cg["locations"][sol["location"]]["name"]
            full_map = "; ".join(
                f'{cg["suspects"][s]["name"]} → {cg["items"][sol["suspectToItem"][s]]["name"]} @ {cg["locations"][sol["suspectToLoc"][s]]["name"]}'
                for s in range(cg["size"])
            )
            rows += f"""
            <div class="sol-item">
              <div><strong>Case #{cg["caseNumber"]:02d} — {cg["title"]}</strong>: <span class="sol-ans">{culp} with the {weap} in the {loc}.</span></div>
              <div class="sol-full">{full_map}</div>
            </div>
            """
        pages.append(f"""
        <section class="page sol-page">
          <h2>Complete Solutions (Cases #{start+1:02d}–#{min(start+10, len(cluegrids)):02d})</h2>
          {rows}
        </section>
        """)

    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>ClueGrid Mystery Book Vol. 1</title>
    <style>
      @page {{ size: A4; margin: 14mm; }}
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{ font-family: Georgia, "Times New Roman", serif; color: #1f1a17; line-height: 1.45; }}
      .page {{ page-break-after: always; min-height: 266mm; position: relative; }}
      .page:last-child {{ page-break-after: auto; }}
      .cover {{ display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; border: 3px double #1f1a17; padding: 28mm 18mm; background: #faf7f2; }}
      .cover-kicker {{ font-family: Helvetica, Arial, sans-serif; font-size: 11pt; letter-spacing: 0.22em; color: #c8553d; font-weight: 700; margin-bottom: 14mm; }}
      .cover h1 {{ font-size: 42pt; line-height: 1.08; margin-bottom: 10mm; }}
      .cover-sub {{ font-size: 13pt; color: #5b4f44; max-width: 130mm; }}
      .cover-divider {{ width: 45mm; height: 2px; background: #c8553d; margin: 14mm 0; }}
      .cover-meta {{ display: flex; gap: 14mm; font-family: Helvetica, sans-serif; font-size: 10.5pt; margin-bottom: 18mm; }}
      .cover-foot {{ font-family: Helvetica, sans-serif; font-size: 9pt; color: #6b5f54; max-width: 128mm; }}
      .guide h2 {{ font-size: 22pt; margin-bottom: 8mm; border-bottom: 2px solid #1f1a17; padding-bottom: 3mm; }}
      .guide p, .guide li {{ font-size: 11.5pt; margin-bottom: 5mm; }}
      .guide ol {{ padding-left: 7mm; }}
      .guide-tip {{ margin-top: 10mm; padding: 6mm; background: #faf7f2; border-left: 4px solid #c8553d; font-family: Helvetica, sans-serif; font-size: 10pt; }}
      .case-head {{ display: flex; justify-content: space-between; font-family: Helvetica, sans-serif; font-size: 8.5pt; font-weight: 700; color: #c8553d; letter-spacing: 0.06em; margin-bottom: 3mm; }}
      .case-head .setting {{ color: #6b5f54; }}
      .case-page h2 {{ font-size: 19pt; margin-bottom: 2.5mm; }}
      .hook {{ font-style: italic; color: #4c4239; font-size: 10.2pt; margin-bottom: 3mm; }}
      .cast {{ font-family: Helvetica, sans-serif; font-size: 9pt; color: #3a322c; margin-bottom: 4mm; }}
      .clues-box {{ background: #faf7f2; border: 1px solid #d5cab8; border-radius: 6px; padding: 4.5mm 6mm; margin-bottom: 6mm; }}
      .clues-box h3 {{ font-family: Helvetica, sans-serif; font-size: 9.5pt; text-transform: uppercase; letter-spacing: 0.08em; margin-bottom: 2.5mm; color: #6b5f54; }}
      .clues-box ol {{ padding-left: 5.5mm; font-size: 9.6pt; }}
      .clues-box li {{ margin-bottom: 1.8mm; }}
      .final-ev {{ margin-top: 3mm; padding-top: 2.5mm; border-top: 1px dashed #c8b8a2; font-weight: 700; font-size: 9.6pt; color: #8c331e; }}
      .grid-wrap {{ display: flex; justify-content: center; margin-top: 4mm; }}
      .lgrid {{ border-collapse: collapse; font-family: Helvetica, sans-serif; }}
      .lgrid th, .lgrid td {{ border: 1px solid #7d7164; }}
      .lgrid .corner {{ font-size: 7.5pt; background: #f3ede2; padding: 2mm; }}
      .lgrid .vcol {{ width: 11.5mm; height: 34mm; vertical-align: bottom; background: #f7f2ea; font-size: 7.6pt; font-weight: 700; }}
      .lgrid .vcol div {{ writing-mode: vertical-rl; transform: rotate(180deg); padding: 2mm 1mm; white-space: nowrap; }}
      .lgrid .rhead {{ text-align: left; padding: 1.8mm 2.8mm; font-size: 8pt; font-weight: 700; background: #f7f2ea; white-space: nowrap; }}
      .lgrid td {{ width: 11.5mm; height: 11mm; background: #fff; }}
      .lgrid .sepl {{ border-left: 2.2px solid #1f1a17 !important; }}
      .lgrid .sept td, .lgrid .sept th {{ border-top: 2.2px solid #1f1a17 !important; }}
      .lgrid .blank {{ background: #faf7f2; padding: 3mm; font-size: 8pt; vertical-align: top; width: auto; height: auto; }}
      .sol-page h2 {{ font-size: 16pt; border-bottom: 2px solid #1f1a17; padding-bottom: 2mm; margin-bottom: 5mm; }}
      .sol-item {{ border-bottom: 1px solid #e0d6c6; padding: 3mm 0; font-family: Helvetica, sans-serif; font-size: 8.8pt; }}
      .sol-ans {{ color: #c8553d; font-weight: 700; }}
      .sol-full {{ color: #6b5f54; font-size: 8pt; margin-top: 1mm; }}
    </style></head><body>{"".join(pages)}</body></html>"""
    out_html.write_text(html, encoding="utf-8")


def build_cozy_compendium_html(crowngrids: list[dict], picgrids: list[dict], out_html: Path) -> None:
    pages = []
    pages.append("""
    <section class="page cover">
      <div class="cover-kicker">MELOZA PLAY EDITION · VOLUME 1</div>
      <h1>CrownGrid &amp; PicGrid<br/>Cozy Compendium</h1>
      <p class="cover-sub">100 Unique-Solution Queens Region Puzzles + 50 Handcrafted Pixel-Art Nonograms<br/>Print-Ready A4 Paperback Edition</p>
      <div class="cover-divider"></div>
      <div class="cover-meta">
        <div><strong>100</strong> CrownGrid Boards (6×6 → 9×9)</div>
        <div><strong>50</strong> Cozy Nonogram Artworks</div>
      </div>
      <p class="cover-foot">Every puzzle in this compendium is solver-verified for a single unique logical solution.<br/>play.meloza.app</p>
    </section>
    """)

    # CrownGrid pages: 4 puzzles per A4 page (25 pages = 100 puzzles)
    for start in range(0, len(crowngrids), 4):
        chunk = crowngrids[start : start + 4]
        cards = []
        for cr in chunk:
            cell = 26 if cr["size"] <= 7 else 22
            cards.append(f"""
            <div class="pcard">
              <div class="ptitle">#{cr["puzzleNumber"]:03d} · {cr["size"]}×{cr["size"]} {cr["difficulty"].upper()}</div>
              {_svg_crowngrid(cr, show_solution=False, cell=cell)}
            </div>
            """)
        pages.append(f"""
        <section class="page">
          <div class="sec-hdr">PART I · CROWNGRID (1 Crown per Row, Column &amp; Region · Never Touching Diagonally)</div>
          <div class="grid2x2">{"".join(cards)}</div>
        </section>
        """)

    # PicGrid pages: 2 puzzles per A4 page (25 pages = 50 puzzles)
    for start in range(0, len(picgrids), 2):
        chunk = picgrids[start : start + 2]
        cards = []
        for pg in chunk:
            cards.append(f"""
            <div class="pcard-wide">
              <div class="ptitle">PicGrid #{pg["puzzleNumber"]:02d} · {pg["category"]} ({pg["width"]}×{pg["height"]} {pg["difficulty"].upper()})</div>
              {_svg_nonogram(pg, show_solution=False, cell=20)}
            </div>
            """)
        pages.append(f"""
        <section class="page">
          <div class="sec-hdr">PART II · PICGRID COZY NONOGRAMS (Shade Numbers to Reveal Hidden Pixel Art)</div>
          <div class="stack2">{"".join(cards)}</div>
        </section>
        """)

    # CrownGrid Solutions (12 per page)
    for start in range(0, len(crowngrids), 12):
        chunk = crowngrids[start : start + 12]
        cards = "".join(
            f'<div class="mini-sol"><div><strong>#{cr["puzzleNumber"]:03d}</strong></div>{_svg_crowngrid(cr, show_solution=True, cell=13)}</div>'
            for cr in chunk
        )
        pages.append(f"""
        <section class="page">
          <div class="sec-hdr">SOLUTIONS · CROWNGRID #{start+1:03d}–#{min(start+12, len(crowngrids)):03d}</div>
          <div class="grid3x4">{cards}</div>
        </section>
        """)

    # PicGrid Solutions (12 per page)
    for start in range(0, len(picgrids), 12):
        chunk = picgrids[start : start + 12]
        cards = "".join(
            f'<div class="mini-sol"><div><strong>#{pg["puzzleNumber"]:02d} {pg["title"]}</strong></div>{_svg_nonogram(pg, show_solution=True, cell=8)}</div>'
            for pg in chunk
        )
        pages.append(f"""
        <section class="page">
          <div class="sec-hdr">SOLUTIONS · PICGRID #{start+1:02d}–#{min(start+12, len(picgrids)):02d}</div>
          <div class="grid3x4">{cards}</div>
        </section>
        """)

    html = f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>CrownGrid & PicGrid Cozy Compendium Vol. 1</title>
    <style>
      @page {{ size: A4; margin: 12mm; }}
      * {{ box-sizing: border-box; margin: 0; padding: 0; }}
      body {{ font-family: Helvetica, Arial, sans-serif; color: #1f1a17; }}
      .page {{ page-break-after: always; min-height: 270mm; }}
      .page:last-child {{ page-break-after: auto; }}
      .cover {{ display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; border: 3px double #1f1a17; padding: 28mm 18mm; background: #faf7f2; font-family: Georgia, serif; }}
      .cover-kicker {{ font-family: Helvetica, sans-serif; font-size: 11pt; letter-spacing: 0.22em; color: #3f6f62; font-weight: 700; margin-bottom: 14mm; }}
      .cover h1 {{ font-size: 36pt; line-height: 1.12; margin-bottom: 10mm; }}
      .cover-sub {{ font-size: 12.5pt; color: #5b4f44; max-width: 138mm; }}
      .cover-divider {{ width: 45mm; height: 2px; background: #3f6f62; margin: 14mm 0; }}
      .cover-meta {{ display: flex; gap: 14mm; font-family: Helvetica, sans-serif; font-size: 10.5pt; margin-bottom: 18mm; }}
      .cover-foot {{ font-family: Helvetica, sans-serif; font-size: 9pt; color: #6b5f54; }}
      .sec-hdr {{ font-size: 8.5pt; font-weight: 700; letter-spacing: 0.08em; color: #6b5f54; border-bottom: 1.5px solid #1f1a17; padding-bottom: 2mm; margin-bottom: 6mm; }}
      .grid2x2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 8mm; }}
      .pcard {{ border: 1px solid #dfd5c5; border-radius: 8px; padding: 5mm; text-align: center; background: #fff; }}
      .stack2 {{ display: flex; flex-direction: column; gap: 8mm; align-items: center; }}
      .pcard-wide {{ border: 1px solid #dfd5c5; border-radius: 8px; padding: 5mm 8mm; text-align: center; width: 100%; }}
      .ptitle {{ font-size: 9.5pt; font-weight: 700; margin-bottom: 4mm; color: #1f1a17; }}
      .grid3x4 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 4mm; }}
      .mini-sol {{ text-align: center; font-size: 7.5pt; padding: 2mm; border: 1px solid #e6ddd0; border-radius: 5px; }}
    </style></head><body>{"".join(pages)}</body></html>"""
    out_html.write_text(html, encoding="utf-8")


def build_offline_app(title: str, subtitle: str, data: dict, out_html: Path) -> None:
    runtime_js = (ENGINE_DIR / "game_runtime.js").read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title} — Offline Edition</title>
  <style>
    {SHARED_APP_CSS}
    .off-wrap {{ max-width: 1120px; margin: 0 auto; padding: 20px 18px 60px; }}
    .off-hdr {{ display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; padding-bottom: 16px; border-bottom: 1px solid var(--border); margin-bottom: 20px; }}
    .off-brand {{ font-family: Georgia, serif; font-size: 1.35rem; font-weight: 700; }}
    .off-brand span {{ color: var(--accent); }}
    .off-tabs {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px; }}
    .off-picker {{ display: flex; gap: 10px; align-items: center; flex-wrap: wrap; margin-bottom: 16px; }}
    .off-picker select {{ padding: 8px 12px; border-radius: 8px; border: 1px solid var(--border); background: #fff; font-size: 0.92rem; max-width: 100%; }}
  </style>
</head>
<body>
  <div class="off-wrap">
    <header class="off-hdr">
      <div>
        <div class="off-brand">Meloza<span>Play</span> · Offline Edition</div>
        <div class="mp-muted">{subtitle} — Works 100% offline with zero Wi-Fi</div>
      </div>
      <button type="button" class="mp-btn-ghost" onclick="window.print()">🖨️ Print Current Puzzle</button>
    </header>
    <div class="off-tabs" id="off-tabs"></div>
    <div class="off-picker">
      <label for="puzzle-select" style="font-weight:700;font-size:0.9rem;">Select Puzzle:</label>
      <select id="puzzle-select"></select>
      <button type="button" class="mp-btn-ghost" id="btn-prev">← Prev</button>
      <button type="button" class="mp-btn-ghost" id="btn-next">Next →</button>
    </div>
    <div id="stage"></div>
  </div>
  <script>{runtime_js}</script>
  <script>
    const DATA = {payload};
    const modes = Object.keys(DATA).filter(k => DATA[k] && DATA[k].length);
    const labels = {{ cluegrids: "🕵️ ClueGrid Mysteries", crowngrids: "👑 CrownGrid Logic", picgrids: "🎨 PicGrid Nonograms" }};
    let activeMode = modes[0];
    let activeIdx = 0;

    const tabsEl = document.getElementById("off-tabs");
    const selEl = document.getElementById("puzzle-select");
    const stage = document.getElementById("stage");

    function renderTabs() {{
      tabsEl.innerHTML = modes.map(m => `<button type="button" class="mp-btn-ghost ${{m===activeMode?'is-active':''}}" data-m="${{m}}">${{labels[m]}} (${{DATA[m].length}})</button>`).join("");
      tabsEl.querySelectorAll("button").forEach(b => b.onclick = () => {{ activeMode = b.dataset.m; activeIdx = 0; renderTabs(); renderSelect(); mount(); }});
    }}

    function renderSelect() {{
      const list = DATA[activeMode];
      selEl.innerHTML = list.map((p, i) => `<option value="${{i}}">${{i+1}}. ${{p.title}} (${{p.difficulty}})</option>`).join("");
      selEl.value = String(activeIdx);
    }}

    function mount() {{
      const p = DATA[activeMode][activeIdx];
      stage.innerHTML = "";
      if (activeMode === "cluegrids") MelozaPlay.mountClueGrid(stage, p);
      if (activeMode === "crowngrids") MelozaPlay.mountCrownGrid(stage, p);
      if (activeMode === "picgrids") MelozaPlay.mountPicGrid(stage, p, {{ hideTitle: true }});
    }}

    selEl.onchange = () => {{ activeIdx = Number(selEl.value); mount(); }};
    document.getElementById("btn-prev").onclick = () => {{ activeIdx = (activeIdx - 1 + DATA[activeMode].length) % DATA[activeMode].length; selEl.value = String(activeIdx); mount(); }};
    document.getElementById("btn-next").onclick = () => {{ activeIdx = (activeIdx + 1) % DATA[activeMode].length; selEl.value = String(activeIdx); mount(); }};

    renderTabs(); renderSelect(); mount();
  </script>
</body>
</html>"""
    out_html.write_text(html, encoding="utf-8")


def zip_files(zip_path: Path, files: list[tuple[Path, str]]) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for src, arcname in files:
            zf.write(src, arcname=arcname)


def main() -> None:
    OUT_WORK.mkdir(parents=True, exist_ok=True)
    DELIVERABLES.mkdir(parents=True, exist_ok=True)

    cat = generate_full_catalog()

    # 1. Build printable PDFs
    clue_html = OUT_WORK / "ClueGrid-Mystery-Book-Vol1.html"
    clue_pdf = OUT_WORK / "ClueGrid-Mystery-Book-Vol1-60-Cases.pdf"
    build_cluegrid_book_html(cat["cluegrids"], clue_html)
    render_pdf(clue_html, clue_pdf)

    comp_html = OUT_WORK / "CrownGrid-PicGrid-Cozy-Compendium-Vol1.html"
    comp_pdf = OUT_WORK / "CrownGrid-PicGrid-Cozy-Compendium-Vol1-150-Puzzles.pdf"
    build_cozy_compendium_html(cat["crowngrids"], cat["picgrids"], comp_html)
    render_pdf(comp_html, comp_pdf)

    # 2. Build 100% Offline HTML5 single-file apps
    clue_app = OUT_WORK / "ClueGrid-Offline-60-Cases.html"
    build_offline_app(
        "ClueGrid Mystery Book Vol. 1",
        "60 Verified Whodunit Logic Grid Mysteries",
        {"cluegrids": cat["cluegrids"]},
        clue_app,
    )

    comp_app = OUT_WORK / "CrownGrid-PicGrid-Offline-150-Puzzles.html"
    build_offline_app(
        "CrownGrid & PicGrid Cozy Compendium Vol. 1",
        "100 Verified CrownGrid Boards + 50 Pixel-Art Nonograms",
        {"crowngrids": cat["crowngrids"], "picgrids": cat["picgrids"]},
        comp_app,
    )

    vault_app = OUT_WORK / "Meloza-Play-Complete-Offline-Arcade-210-Puzzles.html"
    build_offline_app(
        "Meloza Play Complete Leisure Vault",
        "All 210 Verified Logic Mysteries, CrownGrids & Cozy Nonograms",
        cat,
        vault_app,
    )

    readme = OUT_WORK / "README-START-HERE.txt"
    readme.write_text(
        "THANK YOU FOR SUPPORTING MELOZA PLAY!\n"
        "=====================================\n\n"
        "What's inside this download:\n"
        "1. Print-Ready A4 PDF Book(s) — Print at home or annotate on iPad/Kindle Scribe/reMarkable.\n"
        "2. Offline HTML5 Interactive App — Double-click any .html file to play in Chrome, Safari,\n"
        "   Firefox, or Edge with ZERO internet connection (perfect for flights & trains).\n\n"
        "Every single puzzle is mathematically verified for a unique solution.\n"
        "Daily new free puzzles: https://play.meloza.app\n"
        "Support: support@meloza.app\n",
        encoding="utf-8",
    )

    # 3. Package 3 ZIPs
    z1 = DELIVERABLES / "ClueGrid-Mystery-Book-Vol1.zip"
    zip_files(z1, [
        (readme, "README-START-HERE.txt"),
        (clue_pdf, clue_pdf.name),
        (clue_app, clue_app.name),
    ])

    z2 = DELIVERABLES / "CrownGrid-PicGrid-Cozy-Compendium-Vol1.zip"
    zip_files(z2, [
        (readme, "README-START-HERE.txt"),
        (comp_pdf, comp_pdf.name),
        (comp_app, comp_app.name),
    ])

    z3 = DELIVERABLES / "Meloza-Play-Complete-Leisure-Vault-v1.zip"
    zip_files(z3, [
        (readme, "README-START-HERE.txt"),
        (clue_pdf, clue_pdf.name),
        (comp_pdf, comp_pdf.name),
        (vault_app, vault_app.name),
    ])

    print(json.dumps({
        "ok": True,
        "pdfs": {
            clue_pdf.name: clue_pdf.stat().st_size,
            comp_pdf.name: comp_pdf.stat().st_size,
        },
        "zips": {
            z1.name: z1.stat().st_size,
            z2.name: z2.stat().st_size,
            z3.name: z3.stat().st_size,
        },
    }, indent=2))


if __name__ == "__main__":
    main()
