"""
Static site generator for https://play.meloza.app (Meloza Play)
Builds 68+ playable SEO pages, Daily 3-Game Hub, Bookstore, AES-256-GCM Claim page,
sitemap.xml, robots.txt, CNAME, and IndexNow verification key.
"""
from __future__ import annotations
import html
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from engine.puzzles import generate_full_catalog
from engine.sunmoon import generate_sunmoon_catalog
from build_products import SHARED_APP_CSS

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
STATIC_DL = ROOT / "static_downloads"
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
BASE_URL = CONFIG["baseUrl"]
PRODUCTS = CONFIG["products"]

SITE_CSS = SHARED_APP_CSS + """
.wrap { max-width: 1080px; margin: 0 auto; padding: 20px 18px 70px; }
header.site-hdr {
  display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap;
  padding-bottom: 16px; margin-bottom: 24px; border-bottom: 1.5px solid var(--border);
}
.brand { font-family: Georgia, "Times New Roman", serif; font-size: 1.4rem; font-weight: 700; color: var(--ink); text-decoration: none; letter-spacing: -0.02em; }
.brand span { color: var(--accent); }
.nav-links { display: flex; gap: 16px; flex-wrap: wrap; align-items: center; font-size: 0.9rem; font-weight: 600; }
.nav-links a { color: var(--muted); text-decoration: none; }
.nav-links a:hover, .nav-links a.active { color: var(--ink); }
.nav-cta { background: var(--ink); color: #fff !important; padding: 7px 13px; border-radius: 999px; font-size: 0.84rem; }
.nav-cta:hover { background: var(--accent); }
.streak-chip { font-size: 0.82rem; font-weight: 700; padding: 5px 11px; border-radius: 999px; background: #fff4e0; border: 1px solid #e7c888; color: #7a4d00; }

.hero { margin-bottom: 24px; }
.hero h1 { font-family: Georgia, serif; font-size: clamp(1.8rem, 3.6vw, 2.6rem); line-height: 1.15; letter-spacing: -0.02em; margin-bottom: 10px; }
.hero p { color: var(--muted); font-size: 1.03rem; max-width: 740px; }

.daily-tabs { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }
.daily-tab {
  background: var(--surface); border: 1.5px solid var(--border); color: var(--ink);
  padding: 10px 16px; border-radius: 12px; font-size: 0.93rem; font-weight: 700; cursor: pointer;
}
.daily-tab.is-active { background: var(--ink); color: #fff; border-color: var(--ink); }

.section { margin-top: 42px; }
.section-head { display: flex; justify-content: space-between; align-items: baseline; gap: 12px; flex-wrap: wrap; margin-bottom: 14px; }
.section h2 { font-family: Georgia, serif; font-size: 1.45rem; }
.section-head a { color: var(--accent); font-weight: 700; font-size: 0.9rem; text-decoration: none; }

.cards-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 14px; }
.puz-card {
  display: flex; flex-direction: column; justify-content: space-between; gap: 8px;
  background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
  padding: 16px; text-decoration: none; color: var(--ink); transition: transform 0.12s, border-color 0.12s;
}
.puz-card:hover { transform: translateY(-2px); border-color: var(--accent); }
.puz-card h3 { font-family: Georgia, serif; font-size: 1.06rem; }
.puz-card p { color: var(--muted); font-size: 0.86rem; }

.store-banner {
  margin-top: 38px; padding: 26px; border-radius: 18px;
  background: linear-gradient(135deg, #251d18 0%, #3a2b22 100%); color: #faf7f2;
  display: grid; grid-template-columns: 1.3fr 1fr; gap: 22px; align-items: center;
}
@media (max-width: 780px) { .store-banner { grid-template-columns: 1fr; } }
.store-banner h2 { font-family: Georgia, serif; font-size: 1.55rem; margin-bottom: 8px; color: #fff; }
.store-banner p { color: #d9cec2; font-size: 0.95rem; margin-bottom: 14px; }
.store-mini-list { display: flex; flex-direction: column; gap: 10px; }
.store-mini-item {
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.16);
  padding: 12px 14px; border-radius: 12px; text-decoration: none; color: #fff;
}
.store-mini-item:hover { background: rgba(255,255,255,0.14); }
.store-mini-item.is-featured { border-color: #f0b65b; background: rgba(240,182,91,0.14); }
.price-tag { font-weight: 800; font-size: 1.05rem; color: #ffd180; white-space: nowrap; }

.book-tiers { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; margin-top: 22px; }
@media (max-width: 840px) { .book-tiers { grid-template-columns: 1fr; } }
.tier-card {
  background: var(--surface); border: 1.5px solid var(--border); border-radius: 16px;
  padding: 22px; display: flex; flex-direction: column; justify-content: space-between;
}
.tier-card.best { border-color: var(--accent); box-shadow: 0 10px 30px rgba(200,85,61,0.12); position: relative; }
.tier-badge { display: inline-block; font-size: 0.72rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; padding: 4px 9px; border-radius: 999px; background: var(--accent); color: #fff; margin-bottom: 10px; }
.tier-price { font-family: Georgia, serif; font-size: 2.1rem; font-weight: 700; margin: 10px 0; }
.tier-price small { font-family: sans-serif; font-size: 0.82rem; color: var(--muted); font-weight: 500; }
.tier-list { list-style: none; margin: 14px 0 20px; display: flex; flex-direction: column; gap: 8px; font-size: 0.9rem; color: var(--muted); }
.tier-list li::before { content: "✓ "; color: var(--sage); font-weight: 800; }

.prose { background: var(--surface); border: 1px solid var(--border); border-radius: 16px; padding: 28px; }
.prose h1 { font-family: Georgia, serif; font-size: 1.9rem; margin-bottom: 12px; }
.prose h2 { font-family: Georgia, serif; font-size: 1.32rem; margin: 22px 0 8px; }
.prose p, .prose li { color: var(--muted); margin-bottom: 10px; font-size: 0.96rem; }
.prose ul, .prose ol { padding-left: 22px; }

.sm-stage { display: flex; flex-direction: column; align-items: center; gap: 16px; }
.sm-board { display: grid; border: 2.5px solid var(--ink); border-radius: 8px; background: var(--ink); gap: 1.5px; padding: 1.5px; user-select: none; }
.sm-wrap-cell { position: relative; aspect-ratio: 1 / 1; background: #fff; }
.sm-cell { width: 100%; height: 100%; border: none; background: #fff; cursor: pointer; font-size: 1.4rem; display: flex; align-items: center; justify-content: center; transition: background 0.08s; }
.sm-cell.is-locked { background: #f3ede2; cursor: default; }
.sm-cell.is-sun:not(.is-locked) { background: #fff8e6; }
.sm-cell.is-moon:not(.is-locked) { background: #eef2ff; }
.sm-cell.is-bad { background: #ffd6d6 !important; box-shadow: inset 0 0 0 2.5px #d62828; }
.sm-badge { position: absolute; z-index: 5; width: 20px; height: 20px; border-radius: 999px; background: #fff; border: 1.5px solid var(--ink); color: var(--ink); font-size: 0.82rem; font-weight: 800; display: flex; align-items: center; justify-content: center; pointer-events: none; line-height: 1; }
.sm-hbadge { right: -11px; top: 50%; transform: translateY(-50%); }
.sm-vbadge { bottom: -11px; left: 50%; transform: translateX(-50%); }
.sm-badge.is-bad { background: #d62828; color: #fff; border-color: #d62828; }

footer.site-ftr {
  margin-top: 56px; padding-top: 22px; border-top: 1px solid var(--border);
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 14px;
  color: var(--muted); font-size: 0.85rem;
}
footer.site-ftr a { color: var(--muted); text-decoration: none; }
footer.site-ftr a:hover { color: var(--ink); }
"""


def render_shell(
    *,
    title: str,
    description: str,
    canonical_path: str,
    body_html: str,
    root_prefix: str = "./",
    active_nav: str = "",
    extra_scripts: str = "",
    json_ld: dict | None = None,
    noindex: bool = False,
) -> str:
    canonical = BASE_URL + (canonical_path if canonical_path.startswith("/") else "/" + canonical_path)
    ld_html = (
        f'<script type="application/ld+json">{json.dumps(json_ld, ensure_ascii=False)}</script>'
        if json_ld
        else ""
    )
    robots = '<meta name="robots" content="noindex, nofollow" />' if noindex else '<meta name="robots" content="index, follow" />'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(description)}" />
  {robots}
  <link rel="canonical" href="{html.escape(canonical)}" />
  <meta property="og:title" content="{html.escape(title)}" />
  <meta property="og:description" content="{html.escape(description)}" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{html.escape(canonical)}" />
  <link rel="stylesheet" href="{root_prefix}assets/style.css" />
  {ld_html}
</head>
<body>
  <div class="wrap">
    <header class="site-hdr">
      <a class="brand" href="{root_prefix}index.html">Meloza<span>Play</span></a>
      <nav class="nav-links">
        <a href="{root_prefix}index.html" class="{'active' if active_nav=='daily' else ''}">Daily Ritual</a>
        <a href="{root_prefix}cluegrid.html" class="{'active' if active_nav=='cluegrid' else ''}">ClueGrid</a>
        <a href="{root_prefix}crowngrid.html" class="{'active' if active_nav=='crowngrid' else ''}">CrownGrid</a>
        <a href="{root_prefix}sunmoon.html" class="{'active' if active_nav=='sunmoon' else ''}">SunMoon</a>
        <a href="{root_prefix}picgrid.html" class="{'active' if active_nav=='picgrid' else ''}">PicGrid Art</a>
        <a href="{root_prefix}books.html" class="nav-cta">📚 Printable Books</a>
        <span class="streak-chip" id="hdr-streak">🔥 0d · 0 solved</span>
      </nav>
    </header>
    {body_html}
    <footer class="site-ftr">
      <div>© 2026 Meloza Play · Crafted for unhurried minds &amp; cozy focus.</div>
      <div style="display:flex;gap:16px;flex-wrap:wrap;">
        <a href="{root_prefix}how-to-solve-logic-grid-puzzles.html">Logic Grid Guide</a>
        <a href="{root_prefix}queens-puzzle-strategy-guide.html">CrownGrid Strategy</a>
        <a href="{root_prefix}sunmoon-tango-puzzle-strategy-guide.html">SunMoon Tango Guide</a>
        <a href="{root_prefix}linkedin-queens-unlimited-alternative.html">Unlimited Queens</a>
        <a href="{root_prefix}linkedin-tango-unlimited-alternative.html">Unlimited Tango</a>
        <a href="{root_prefix}printable-puzzle-books-for-flights.html">Offline Travel Books</a>
        <a href="{root_prefix}books.html">Bookshop</a>
        <a href="{root_prefix}terms.html">Terms</a>
        <a href="{root_prefix}privacy.html">Privacy</a>
        <a href="{root_prefix}refund.html">Refunds</a>
      </div>
    </footer>
  </div>
  <script src="{root_prefix}assets/game_runtime.js"></script>
  <script>
    (function(){{
      function syncHdr(){{
        const s = window.MelozaPlay ? MelozaPlay.getStats() : {{streak:0,solved:{{}}}};
        const el = document.getElementById("hdr-streak");
        if (el) el.textContent = "🔥 " + (s.streak || 0) + "d · " + Object.keys(s.solved || {{}}).length + " solved";
      }}
      syncHdr();
      window.addEventListener("meloza:stats", syncHdr);
    }})();
  </script>
  {extra_scripts}
  <script data-meloza-analytics="play">(function(){{try{{if(location.protocol!=='https:'||navigator.webdriver||/bot|crawl|spider|slurp|headless|lighthouse|pagespeed|gtmetrix|pingdom|curl|wget|python/i.test(navigator.userAgent||''))return;var s='play',d=new Date(Date.now()+288e5).toISOString().slice(0,10).replace(/-/g,'_'),b='https://abacus.jasoncameron.dev/hit/meloza_analytics_9f4c2e8a/';fetch(b+'pv_'+s+'_'+d,{{mode:'cors',keepalive:true}}).catch(function(){{}});fetch(b+'tot_'+s,{{mode:'cors',keepalive:true}}).catch(function(){{}});var k='_mz_uv_'+s+'_'+d;if(!localStorage.getItem(k)){{localStorage.setItem(k,'1');fetch(b+'uv_'+s+'_'+d,{{mode:'cors',keepalive:true}}).catch(function(){{}});}}}}catch(e){{}}}})();</script>
</body>
</html>"""


def store_banner_html(root_prefix: str = "./") -> str:
    return f"""
    <section class="store-banner">
      <div>
        <span class="mp-pill" style="background:rgba(255,255,255,0.14);color:#ffd180;border-color:rgba(255,209,128,0.35);">UNPLUGGED EDITIONS</span>
        <h2>Take 210 Solver-Verified Puzzles Offline</h2>
        <p>Love slow coffee mornings, long flights, or screen-free weekends? Download our print-ready A4 PDF puzzle books &amp; 100% offline HTML5 interactive editions — instant download, one-time payment, zero subscriptions.</p>
        <a class="mp-btn-primary" href="{root_prefix}books.html">Explore the Bookshop →</a>
      </div>
      <div class="store-mini-list">
        <a class="store-mini-item" href="{PRODUCTS['cluegrid_vol1']['url']}" target="_blank" rel="noopener">
          <div><strong>ClueGrid Mystery Book Vol. 1</strong><div style="font-size:0.8rem;color:#d9cec2;">60 Whodunit Cases · A4 PDF + Offline App</div></div>
          <span class="price-tag">{PRODUCTS['cluegrid_vol1']['price']}</span>
        </a>
        <a class="store-mini-item" href="{PRODUCTS['compendium_vol1']['url']}" target="_blank" rel="noopener">
          <div><strong>CrownGrid &amp; PicGrid Compendium</strong><div style="font-size:0.8rem;color:#d9cec2;">100 CrownGrids + 50 Cozy Nonograms</div></div>
          <span class="price-tag">{PRODUCTS['compendium_vol1']['price']}</span>
        </a>
        <a class="store-mini-item is-featured" href="{PRODUCTS['vault_v1']['url']}" target="_blank" rel="noopener">
          <div><strong>⭐ Complete Leisure Vault (210 Puzzles)</strong><div style="font-size:0.8rem;color:#f3dfc1;">Both PDF Books + Unified Offline Arcade</div></div>
          <span class="price-tag">{PRODUCTS['vault_v1']['price']}</span>
        </a>
      </div>
    </section>
    """


def build_all() -> None:
    if DOCS.exists():
        shutil.rmtree(DOCS)
    (DOCS / "assets").mkdir(parents=True, exist_ok=True)
    (DOCS / "cluegrid").mkdir(parents=True, exist_ok=True)
    (DOCS / "crowngrid").mkdir(parents=True, exist_ok=True)
    (DOCS / "sunmoon").mkdir(parents=True, exist_ok=True)
    (DOCS / "picgrid").mkdir(parents=True, exist_ok=True)
    (DOCS / "downloads").mkdir(parents=True, exist_ok=True)

    # Copy CSS, runtime JS, and encrypted deliverables
    (DOCS / "assets" / "style.css").write_text(SITE_CSS, encoding="utf-8")
    shutil.copy2(ROOT / "engine" / "game_runtime.js", DOCS / "assets" / "game_runtime.js")
    if STATIC_DL.exists():
        for enc in STATIC_DL.glob("*.enc"):
            shutil.copy2(enc, DOCS / "downloads" / enc.name)

    cat = generate_full_catalog()
    web_clue = cat["cluegrids"][:30]
    web_crown = cat["crowngrids"][:20]
    web_sunmoon = generate_sunmoon_catalog(30)
    web_pic = cat["picgrids"][:15]

    sitemap_urls: list[str] = []

    # 1. Homepage (Daily 4-Game Quartet rotating automatically by calendar day)
    daily_payload = json.dumps(
        {
            "cluegrids": web_clue,
            "crowngrids": web_crown,
            "sunmoons": web_sunmoon,
            "picgrids": web_pic,
        },
        ensure_ascii=False,
    )
    featured_clue_cards = "".join(
        f'<a class="puz-card" href="./cluegrid/{p["slug"]}.html">'
        f'<div><span class="mp-pill">{p["difficulty"]}</span><span class="mp-pill">{p["size"]}×{p["size"]}</span></div>'
        f'<h3>Case #{p["caseNumber"]:02d}: {html.escape(p["title"])}</h3>'
        f'<p>{html.escape(p["setting"])} — {html.escape(p["genre"])}</p></a>'
        for p in web_clue[:6]
    )
    featured_crown_cards = "".join(
        f'<a class="puz-card" href="./crowngrid/{p["slug"]}.html">'
        f'<div><span class="mp-pill">{p["difficulty"]}</span><span class="mp-pill">{p["size"]}×{p["size"]}</span></div>'
        f'<h3>{html.escape(p["title"])}</h3>'
        f'<p>Solver-verified unique Queens region logic board.</p></a>'
        for p in web_crown[:6]
    )
    featured_sunmoon_cards = "".join(
        f'<a class="puz-card" href="./sunmoon/{p["slug"]}.html">'
        f'<div><span class="mp-pill">{p["difficulty"]}</span><span class="mp-pill">{p["size"]}×{p["size"]}</span></div>'
        f'<h3>{html.escape(p["title"])}</h3>'
        f'<p>Tango-style ☀️/🌙 balance logic grid with = and × clues.</p></a>'
        for p in web_sunmoon[:6]
    )
    featured_pic_cards = "".join(
        f'<a class="puz-card" href="./picgrid/{p["slug"]}.html">'
        f'<div><span class="mp-pill">{p["category"]}</span><span class="mp-pill">{p["width"]}×{p["height"]}</span></div>'
        f'<h3>PicGrid #{p["puzzleNumber"]:02d}: {html.escape(p["title"])}</h3>'
        f'<p>Relaxing pixel-art nonogram with full-color reveal.</p></a>'
        for p in web_pic[:6]
    )

    index_body = f"""
    <section class="hero">
      <span class="mp-pill mp-pill-diff">FREE DAILY BRAIN CRAFT · 4 GAMES · ZERO SIGNUP</span>
      <h1>Unhurried Daily Puzzles for Quiet Minds.</h1>
      <p>Spend 5–15 calm minutes solving a whodunit logic mystery, a CrownGrid Queens board, a SunMoon Tango balance grid, and a cozy pixel-art Nonogram. Every single puzzle is mathematically verified for one unique solution.</p>
    </section>

    <div class="daily-tabs" role="tablist">
      <button type="button" class="daily-tab is-active" data-tab="clue">🕵️ Daily ClueGrid</button>
      <button type="button" class="daily-tab" data-tab="crown">👑 Daily CrownGrid</button>
      <button type="button" class="daily-tab" data-tab="sunmoon">☀️ Daily SunMoon</button>
      <button type="button" class="daily-tab" data-tab="pic">🎨 Daily PicGrid</button>
    </div>
    <div id="daily-stage"></div>

    {store_banner_html("./")}

    <section class="section">
      <div class="section-head">
        <h2>☀️ SunMoon Balance — Tango Logic (30 Free Boards · NEW)</h2>
        <a href="./sunmoon.html">Browse all 30 boards →</a>
      </div>
      <div class="cards-grid">{featured_sunmoon_cards}</div>
    </section>

    <section class="section">
      <div class="section-head">
        <h2>🕵️ ClueGrid Deduction Mysteries (30 Free Cases)</h2>
        <a href="./cluegrid.html">Browse all 30 cases →</a>
      </div>
      <div class="cards-grid">{featured_clue_cards}</div>
    </section>

    <section class="section">
      <div class="section-head">
        <h2>👑 CrownGrid Region Logic (20 Free Boards)</h2>
        <a href="./crowngrid.html">Browse all 20 boards →</a>
      </div>
      <div class="cards-grid">{featured_crown_cards}</div>
    </section>

    <section class="section">
      <div class="section-head">
        <h2>🎨 PicGrid Cozy Nonograms (15 Free Pixel Artworks)</h2>
        <a href="./picgrid.html">Browse all 15 artworks →</a>
      </div>
      <div class="cards-grid">{featured_pic_cards}</div>
    </section>
    """

    index_script = f"""
    <script>
      const DAILY_POOL = {daily_payload};
      const dayNum = Math.floor(Date.now() / 86400000);
      const todayClue = DAILY_POOL.cluegrids[dayNum % DAILY_POOL.cluegrids.length];
      const todayCrown = DAILY_POOL.crowngrids[dayNum % DAILY_POOL.crowngrids.length];
      const todaySunMoon = DAILY_POOL.sunmoons[dayNum % DAILY_POOL.sunmoons.length];
      const todayPic = DAILY_POOL.picgrids[dayNum % DAILY_POOL.picgrids.length];
      const stage = document.getElementById("daily-stage");

      function openTab(tab) {{
        document.querySelectorAll(".daily-tab").forEach(b => b.classList.toggle("is-active", b.dataset.tab === tab));
        stage.innerHTML = "";
        if (tab === "clue") MelozaPlay.mountClueGrid(stage, todayClue, {{ nextUrl: "./cluegrid.html" }});
        if (tab === "crown") MelozaPlay.mountCrownGrid(stage, todayCrown, {{ nextUrl: "./crowngrid.html" }});
        if (tab === "sunmoon") MelozaPlay.mountSunMoon(stage, todaySunMoon, {{ nextUrl: "./sunmoon.html" }});
        if (tab === "pic") MelozaPlay.mountPicGrid(stage, todayPic, {{ hideTitle: true, nextUrl: "./picgrid.html" }});
      }}
      document.querySelectorAll(".daily-tab").forEach(b => b.addEventListener("click", () => openTab(b.dataset.tab)));
      openTab("clue");
    </script>
    """
    (DOCS / "index.html").write_text(
        render_shell(
            title="Meloza Play — Free Daily Murder Mystery Logic Grids, CrownGrid, SunMoon Tango & Cozy Nonograms",
            description="Play free daily logic grid whodunit mysteries (ClueGrid), Queens region puzzles (CrownGrid), SunMoon Tango balance grids, and cozy pixel-art Nonograms (PicGrid). 100% solver-verified unique solutions.",
            canonical_path="/",
            body_html=index_body,
            active_nav="daily",
            extra_scripts=index_script,
            json_ld={
                "@context": "https://schema.org",
                "@type": "WebSite",
                "name": "Meloza Play",
                "url": BASE_URL,
                "description": "Free daily logic grid murder mysteries, Queens region puzzles, SunMoon Tango balance grids, cozy pixel-art nonograms, and printable offline puzzle books.",
            },
        ),
        encoding="utf-8",
    )
    sitemap_urls.append(f"{BASE_URL}/")

    # 2. Category Hubs
    def write_hub(filename: str, nav: str, h1: str, desc: str, cards_html: str) -> None:
        body = f"""
        <section class="hero">
          <h1>{h1}</h1>
          <p>{desc}</p>
        </section>
        <div class="cards-grid">{cards_html}</div>
        {store_banner_html("./")}
        """
        (DOCS / filename).write_text(
            render_shell(title=f"{h1} — Meloza Play", description=desc, canonical_path=f"/{filename}", body_html=body, active_nav=nav),
            encoding="utf-8",
        )
        sitemap_urls.append(f"{BASE_URL}/{filename}")

    write_hub(
        "cluegrid.html",
        "cluegrid",
        "ClueGrid Murder & Heist Logic Mysteries",
        "30 free interactive Murdle-style deduction puzzles across Victorian manors, sleeper trains, museums, and cozy bookshops. Want 60 printable & offline cases? Grab Vol. 1 in the Bookshop.",
        "".join(
            f'<a class="puz-card" href="./cluegrid/{p["slug"]}.html">'
            f'<div><span class="mp-pill">{p["difficulty"]}</span><span class="mp-pill">{p["size"]}×{p["size"]}</span></div>'
            f'<h3>Case #{p["caseNumber"]:02d}: {html.escape(p["title"])}</h3>'
            f'<p>{html.escape(p["setting"])} · {len(p["clues"])} clues</p></a>'
            for p in web_clue
        ),
    )

    write_hub(
        "crowngrid.html",
        "crowngrid",
        "CrownGrid — Unlimited Queens Region Logic Puzzles",
        "20 free interactive Queens / Star Battle logic boards from 6×6 warm-ups to 8×8 challenges. Place one crown per row, column, and color region without touching diagonally.",
        "".join(
            f'<a class="puz-card" href="./crowngrid/{p["slug"]}.html">'
            f'<div><span class="mp-pill">{p["difficulty"]}</span><span class="mp-pill">{p["size"]}×{p["size"]}</span></div>'
            f'<h3>{html.escape(p["title"])}</h3>'
            f'<p>Mathematically verified single-solution region board.</p></a>'
            for p in web_crown
        ),
    )

    write_hub(
        "sunmoon.html",
        "sunmoon",
        "SunMoon — Unlimited Tango / Binairo+ Logic Puzzles",
        "30 free solver-verified Sun & Moon balance puzzles (6×6 Easy, 6×6 Classic, 8×8 Master). Equal suns and moons per row & column, no three in a row, obey = and × edge signs.",
        "".join(
            f'<a class="puz-card" href="./sunmoon/{p["slug"]}.html">'
            f'<div><span class="mp-pill">{p["difficulty"]}</span><span class="mp-pill">{p["size"]}×{p["size"]}</span></div>'
            f'<h3>{html.escape(p["title"])}</h3>'
            f'<p>Unique-solution Tango balance logic grid with {len(p["hSigns"])+len(p["vSigns"])} =/× clues.</p></a>'
            for p in web_sunmoon
        ),
    )

    write_hub(
        "picgrid.html",
        "picgrid",
        "PicGrid — Cozy Pixel-Art Nonograms (Picross)",
        "15 relaxing 10×10 pixel-art nonogram puzzles inspired by cafés, woodland creatures, bonsai, and quiet evenings. Shade squares to reveal colorful pixel illustrations.",
        "".join(
            f'<a class="puz-card" href="./picgrid/{p["slug"]}.html">'
            f'<div><span class="mp-pill">{p["category"]}</span><span class="mp-pill">{p["difficulty"]}</span></div>'
            f'<h3>PicGrid #{p["puzzleNumber"]:02d}: {html.escape(p["title"])}</h3>'
            f'<p>{p["width"]}×{p["height"]} cozy pixel-art logic grid.</p></a>'
            for p in web_pic
        ),
    )

    # 3. 30 Individual ClueGrid Mystery Pages
    for idx, p in enumerate(web_clue):
        nxt = web_clue[(idx + 1) % len(web_clue)]
        related = "".join(
            f'<a class="puz-card" href="./{web_clue[(idx + k) % len(web_clue)]["slug"]}.html">'
            f'<h3>Case #{web_clue[(idx + k) % len(web_clue)]["caseNumber"]:02d}: {html.escape(web_clue[(idx + k) % len(web_clue)]["title"])}</h3>'
            f'<p>{html.escape(web_clue[(idx + k) % len(web_clue)]["genre"])} · {web_clue[(idx + k) % len(web_clue)]["difficulty"]}</p></a>'
            for k in (1, 2, 3)
        )
        body = f"""
        <div id="puzzle-stage"></div>
        <section class="section">
          <div class="section-head"><h2>More Logic Mysteries to Solve</h2><a href="../cluegrid.html">All 30 Free Cases →</a></div>
          <div class="cards-grid">{related}</div>
        </section>
        {store_banner_html("../")}
        """
        script = f"""<script>MelozaPlay.mountClueGrid(document.getElementById("puzzle-stage"), {json.dumps(p, ensure_ascii=False)}, {{ nextUrl: "./{nxt["slug"]}.html" }});</script>"""
        path = f"/cluegrid/{p['slug']}.html"
        (DOCS / "cluegrid" / f"{p['slug']}.html").write_text(
            render_shell(
                title=f"Case #{p['caseNumber']:02d}: {p['title']} — Free Logic Grid Mystery | Meloza Play",
                description=f"Solve {p['title']}, a {p['difficulty']} {p['size']}x{p['size']} {p['genre']} logic grid puzzle set in {p['setting']}. Free online interactive deduction game with verified unique solution.",
                canonical_path=path,
                body_html=body,
                root_prefix="../",
                active_nav="cluegrid",
                extra_scripts=script,
                json_ld={
                    "@context": "https://schema.org",
                    "@type": "VideoGame",
                    "name": f"ClueGrid Case #{p['caseNumber']:02d}: {p['title']}",
                    "genre": ["Puzzle", "Mystery", "Logic Grid"],
                    "gamePlatform": "Web Browser",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                },
            ),
            encoding="utf-8",
        )
        sitemap_urls.append(BASE_URL + path)

    # 4. 20 Individual CrownGrid Pages
    for idx, p in enumerate(web_crown):
        nxt = web_crown[(idx + 1) % len(web_crown)]
        related = "".join(
            f'<a class="puz-card" href="./{web_crown[(idx + k) % len(web_crown)]["slug"]}.html">'
            f'<h3>{html.escape(web_crown[(idx + k) % len(web_crown)]["title"])}</h3>'
            f'<p>{web_crown[(idx + k) % len(web_crown)]["size"]}×{web_crown[(idx + k) % len(web_crown)]["size"]} unique-solution board</p></a>'
            for k in (1, 2, 3)
        )
        body = f"""
        <div id="puzzle-stage"></div>
        <section class="section">
          <div class="section-head"><h2>More CrownGrid Boards</h2><a href="../crowngrid.html">All 20 Free Boards →</a></div>
          <div class="cards-grid">{related}</div>
        </section>
        {store_banner_html("../")}
        """
        script = f"""<script>MelozaPlay.mountCrownGrid(document.getElementById("puzzle-stage"), {json.dumps(p, ensure_ascii=False)}, {{ nextUrl: "./{nxt["slug"]}.html" }});</script>"""
        path = f"/crowngrid/{p['slug']}.html"
        (DOCS / "crowngrid" / f"{p['slug']}.html").write_text(
            render_shell(
                title=f"{p['title']} — Play Free Queens Region Puzzle Online | Meloza Play",
                description=f"Play {p['title']} online for free. Place one crown in every row, column, and colored region without touching diagonally. Verified unique solution.",
                canonical_path=path,
                body_html=body,
                root_prefix="../",
                active_nav="crowngrid",
                extra_scripts=script,
            ),
            encoding="utf-8",
        )
        sitemap_urls.append(BASE_URL + path)

    # 5. 15 Individual PicGrid Pages
    for idx, p in enumerate(web_pic):
        nxt = web_pic[(idx + 1) % len(web_pic)]
        related = "".join(
            f'<a class="puz-card" href="./{web_pic[(idx + k) % len(web_pic)]["slug"]}.html">'
            f'<h3>PicGrid #{web_pic[(idx + k) % len(web_pic)]["puzzleNumber"]:02d}: {html.escape(web_pic[(idx + k) % len(web_pic)]["title"])}</h3>'
            f'<p>{web_pic[(idx + k) % len(web_pic)]["category"]} · {web_pic[(idx + k) % len(web_pic)]["width"]}×{web_pic[(idx + k) % len(web_pic)]["height"]}</p></a>'
            for k in (1, 2, 3)
        )
        body = f"""
        <div id="puzzle-stage"></div>
        <section class="section">
          <div class="section-head"><h2>More Cozy Pixel-Art Nonograms</h2><a href="../picgrid.html">All 15 Free Artworks →</a></div>
          <div class="cards-grid">{related}</div>
        </section>
        {store_banner_html("../")}
        """
        script = f"""<script>MelozaPlay.mountPicGrid(document.getElementById("puzzle-stage"), {json.dumps(p, ensure_ascii=False)}, {{ nextUrl: "./{nxt["slug"]}.html" }});</script>"""
        path = f"/picgrid/{p['slug']}.html"
        (DOCS / "picgrid" / f"{p['slug']}.html").write_text(
            render_shell(
                title=f"{p['title']} Nonogram ({p['width']}×{p['height']}) — Play Free PicGrid Online | Meloza Play",
                description=f"Play the {p['title']} ({p['category']}) cozy {p['width']}x{p['height']} pixel-art nonogram puzzle online for free. Solver-verified unique picross grid.",
                canonical_path=path,
                body_html=body,
                root_prefix="../",
                active_nav="picgrid",
                extra_scripts=script,
            ),
            encoding="utf-8",
        )
        sitemap_urls.append(BASE_URL + path)

    # 5b. 30 Individual SunMoon (Tango) Pages
    for idx, p in enumerate(web_sunmoon):
        nxt = web_sunmoon[(idx + 1) % len(web_sunmoon)]
        related = "".join(
            f'<a class="puz-card" href="./{web_sunmoon[(idx + k) % len(web_sunmoon)]["slug"]}.html">'
            f'<h3>{html.escape(web_sunmoon[(idx + k) % len(web_sunmoon)]["title"])}</h3>'
            f'<p>{web_sunmoon[(idx + k) % len(web_sunmoon)]["size"]}×{web_sunmoon[(idx + k) % len(web_sunmoon)]["size"]} Tango balance board</p></a>'
            for k in (1, 2, 3)
        )
        body = f"""
        <div id="puzzle-stage"></div>
        <section class="section">
          <div class="section-head"><h2>More SunMoon Tango Boards</h2><a href="../sunmoon.html">All 30 Free Boards →</a></div>
          <div class="cards-grid">{related}</div>
        </section>
        {store_banner_html("../")}
        """
        script = f"""<script>MelozaPlay.mountSunMoon(document.getElementById("puzzle-stage"), {json.dumps(p, ensure_ascii=False)}, {{ nextUrl: "./{nxt["slug"]}.html" }});</script>"""
        path = f"/sunmoon/{p['slug']}.html"
        (DOCS / "sunmoon" / f"{p['slug']}.html").write_text(
            render_shell(
                title=f"{p['title']} — Play Free SunMoon Tango Puzzle Online | Meloza Play",
                description=f"Play {p['title']} online for free. Fill the {p['size']}x{p['size']} Tango / Binairo+ board with equal Suns and Moons, no three in a row, respecting = and × edge clues. Verified unique solution.",
                canonical_path=path,
                body_html=body,
                root_prefix="../",
                active_nav="sunmoon",
                extra_scripts=script,
                json_ld={
                    "@context": "https://schema.org",
                    "@type": "VideoGame",
                    "name": p["title"],
                    "genre": ["Puzzle", "Logic", "Tango", "Binairo"],
                    "gamePlatform": "Web Browser",
                    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
                },
            ),
            encoding="utf-8",
        )
        sitemap_urls.append(BASE_URL + path)

    # 6. Bookshop Page (books.html)
    books_body = f"""
    <section class="hero">
      <span class="mp-pill mp-pill-diff">INSTANT DOWNLOAD · PRINT-READY PDF + OFFLINE HTML5 APP</span>
      <h1>The Meloza Play Bookshop</h1>
      <p>Made for quiet weekends, café tables, long-haul flights, and screen-free evenings. Every edition includes a crisp A4 printable PDF paperback layout (with complete solutions) plus a 100% offline single-file HTML5 app that works forever without Wi-Fi.</p>
    </section>

    <div class="book-tiers">
      <div class="tier-card">
        <div>
          <span class="mp-pill">MYSTERY EDITION</span>
          <h2 style="font-family:Georgia,serif;margin-top:8px;">ClueGrid Mystery Book Vol. 1</h2>
          <div class="tier-price">$14 <small>USD · one-time</small></div>
          <ul class="tier-list">
            <li>60 solver-verified whodunit logic mysteries</li>
            <li>12 Novice (3×3), 30 Detective (4×4), 18 Mastermind (4×4)</li>
            <li>68-page print-ready A4 PDF book + full solutions</li>
            <li>100% offline HTML5 ClueGrid interactive app</li>
            <li>Print at home or annotate on iPad / reMarkable</li>
          </ul>
        </div>
        <a class="mp-btn-ghost" style="text-align:center;padding:12px;" href="{PRODUCTS['cluegrid_vol1']['url']}" target="_blank" rel="noopener">Get ClueGrid Vol. 1 ($14) →</a>
      </div>

      <div class="tier-card best">
        <div>
          <span class="tier-badge">BEST VALUE · ALL 210 PUZZLES</span>
          <h2 style="font-family:Georgia,serif;">Complete Leisure Vault v1</h2>
          <div class="tier-price">$29 <small>USD · one-time</small></div>
          <ul class="tier-list">
            <li><strong>Both</strong> print-ready A4 PDF books (133 total pages)</li>
            <li>All 60 ClueGrid Mysteries + 100 CrownGrids + 50 PicGrids</li>
            <li>Unified 210-puzzle 100% offline HTML5 Arcade</li>
            <li>Built-in 1-click worksheet printer for any puzzle</li>
            <li>Instant browser decryption + lifetime personal license</li>
          </ul>
        </div>
        <a class="mp-btn-primary" style="text-align:center;padding:13px;" href="{PRODUCTS['vault_v1']['url']}" target="_blank" rel="noopener">Unlock Complete Vault ($29) →</a>
      </div>

      <div class="tier-card">
        <div>
          <span class="mp-pill">COZY LOGIC EDITION</span>
          <h2 style="font-family:Georgia,serif;margin-top:8px;">CrownGrid &amp; PicGrid Compendium</h2>
          <div class="tier-price">$16 <small>USD · one-time</small></div>
          <ul class="tier-list">
            <li>100 verified CrownGrid boards (6×6 Easy → 9×9 Master)</li>
            <li>50 handcrafted cozy pixel-art PicGrid Nonograms</li>
            <li>65-page crisp vector A4 PDF book + visual solutions</li>
            <li>100% offline HTML5 interactive edition included</li>
            <li>Zero guesswork — every single grid uniquely solvable</li>
          </ul>
        </div>
        <a class="mp-btn-ghost" style="text-align:center;padding:12px;" href="{PRODUCTS['compendium_vol1']['url']}" target="_blank" rel="noopener">Get Cozy Compendium ($16) →</a>
      </div>
    </div>

    <section class="prose" style="margin-top:32px;">
      <h2>Frequently Asked Questions</h2>
      <p><strong>How is my purchase delivered?</strong> Immediately after checkout via Creem, you are redirected straight to our instant claim page where your ZIP bundle is decrypted locally in your browser and downloaded right away.</p>
      <p><strong>Does the offline app really work on airplanes?</strong> Yes! Every HTML5 edition is completely self-contained in a single file with zero external scripts or network calls. Open it in Safari, Chrome, Edge, or Firefox anywhere.</p>
      <p><strong>What if I have an issue or lose my file?</strong> Email <a href="mailto:support@meloza.app">support@meloza.app</a> with your order receipt anytime. We also honor a 14-day no-hassle refund policy if the files don't work for you.</p>
    </section>
    """
    (DOCS / "books.html").write_text(
        render_shell(
            title="Printable Logic Puzzle Books & Offline Games — Meloza Play Bookshop",
            description="Download print-ready A4 PDF logic grid mystery books, Queens/CrownGrid puzzle books, cozy nonograms, and 100% offline HTML5 editions.",
            canonical_path="/books.html",
            body_html=books_body,
        ),
        encoding="utf-8",
    )
    sitemap_urls.append(f"{BASE_URL}/books.html")

    # 7. High-intent SEO Guides (3 guides)
    guides = [
        (
            "how-to-solve-logic-grid-puzzles.html",
            "How to Solve Murder Mystery Logic Grid Puzzles (Zero-Guesswork Guide)",
            "Master Murdle-style logic grid deduction puzzles with cross-elimination, transitive chaining, and pencil notation.",
            """
            <h1>How to Solve Logic Grid Mysteries Without Guessing</h1>
            <p>Logic grid mysteries (popularized by classic puzzle magazines and <em>Murdle</em>) are among the most rewarding ways to unwind. Every case gives you suspects, items, and locations with a strict one-to-one mapping.</p>
            <h2>1. Start With Hard Eliminations (×) and Confirmations (✓)</h2>
            <p>Whenever a clue gives a direct match (e.g., <em>"Baroness Vance carried the Brass Candlestick"</em>), mark ✓ in that cell and immediately mark × across the rest of that row and column inside the same sub-grid.</p>
            <h2>2. Use Transitive Bridging Across Sub-Grids</h2>
            <p>This is where 80% of breakthroughs happen: if Suspect A has Item X, and Item X was NOT in Location L, then Suspect A was NOT in Location L. Copy every negative and positive link across the L-shaped matrix.</p>
            <h2>3. Split Either/Or Clues Last</h2>
            <p>Hold disjunctive clues (<em>"either the Conservatory or the Library"</em>) until one option gets eliminated by another clue — the moment one half turns ×, the other locks in as ✓.</p>
            <p><a class="mp-btn-primary" href="./cluegrid.html">Practice on 25 Free ClueGrid Mysteries →</a></p>
            """,
        ),
        (
            "queens-puzzle-strategy-guide.html",
            "CrownGrid (Queens Puzzle) Strategy Guide: 5 Patterns to Solve Faster",
            "Learn the 5 essential logic techniques to solve Queens / Star Battle region puzzles (6x6 to 9x9) smoothly without guessing.",
            """
            <h1>CrownGrid (Queens Region Logic) Strategy Guide</h1>
            <p>CrownGrid combines the elegance of N-Queens with colorful polyomino regions: place exactly one crown in every row, every column, and every colored region, with no two crowns touching orthogonally or diagonally.</p>
            <h2>1. Hunt for Small &amp; Single-Row Regions First</h2>
            <p>If an entire colored region lies inside a single row (or single column), its crown MUST be in that row — meaning every <em>other</em> cell in that row outside the region can immediately be marked ×!</p>
            <h2>2. Use the Diagonal-Touch Elimination Box</h2>
            <p>Whenever a region has only 2 or 3 cells remaining, look for cells that are adjacent (even diagonally) to <em>all</em> remaining cells of that region. Those shared neighbors can never hold a crown.</p>
            <h2>3. Pair-Lock Two Regions Into Two Columns</h2>
            <p>If two different color regions are both confined to the same two columns, those two columns are completely claimed — cross out all other regions inside those columns.</p>
            <p><a class="mp-btn-primary" href="./crowngrid.html">Play 20 Free CrownGrid Boards Now →</a></p>
            """,
        ),
        (
            "printable-puzzle-books-for-flights.html",
            "Best Printable Logic Puzzle Books & Offline Games for Long Flights",
            "Screen-free A4 printable murder mystery logic grids, Queens puzzles, and cozy nonograms + zero-Wi-Fi HTML5 offline puzzle apps.",
            """
            <h1>Unplugged Entertainment for Flights, Trains &amp; Quiet Weekends</h1>
            <p>Long flights and offline commutes are the rare modern moments where nobody can ping you. Instead of doomscrolling downloaded feeds, a crisp pencil-and-paper logic book or an offline puzzle archive turns four hours into genuine calm flow.</p>
            <h2>Why Print-Ready PDF + Offline HTML5 Beats Subscription Apps</h2>
            <ul>
              <li><strong>Zero airplane Wi-Fi needed:</strong> Our offline HTML5 editions live in a single local file on your laptop or phone.</li>
              <li><strong>Works on paper, iPad, Kindle Scribe &amp; reMarkable:</strong> Clean A4 vector typography designed specifically for annotation and home printing.</li>
              <li><strong>100% solver-verified:</strong> Never get stuck on an unsolvable print typo mid-flight.</li>
            </ul>
            <p><a class="mp-btn-primary" href="./books.html">Browse the Printable Bookshop ($14–$29) →</a></p>
            """,
        ),
        (
            "sunmoon-tango-puzzle-strategy-guide.html",
            "How to Solve SunMoon (Tango) Puzzles: 5 Zero-Guesswork Patterns",
            "Master SunMoon / LinkedIn Tango balance puzzles (6x6 & 8x8) using double-symbol flanking, = / × edge chains, and row balance counting.",
            """
            <h1>How to Solve SunMoon (Tango) Logic Puzzles Without Guessing</h1>
            <p>SunMoon (also known as <em>Tango</em> or <em>Binairo+</em>) is a crisp 2-minute balance puzzle: fill every square with ☀️ or 🌙 so every row and column holds equal counts, no three identical symbols ever sit in a row, and every <code>=</code> or <code>×</code> border sign is obeyed.</p>
            <h2>1. Cap Every Pair Immediately</h2>
            <p>Whenever two identical symbols touch (<code>☀️☀️</code>), both cells immediately beside them MUST be the opposite symbol (<code>🌙☀️☀️🌙</code>). The same applies to split pairs (<code>☀️ _ ☀️</code> forces <code>🌙</code> in the middle).</p>
            <h2>2. Exploit <code>=</code> Next to a Known Symbol or Edge Pair</h2>
            <p>If two empty cells are joined by <code>=</code> and sit immediately beside a <code>☀️</code>, neither of the joined cells can be <code>☀️</code> (otherwise you'd create three suns in a row!) — so BOTH must instantly become <code>🌙</code>!</p>
            <h2>3. Count Remaining Quota With <code>×</code> Pairs</h2>
            <p>Every <code>×</code> pair automatically contains exactly one ☀️ and one 🌙. On a 6×6 board (quota 3 each), if a row already has two ☀️ plus an unresolved <code>×</code> pair, that <code>×</code> pair uses the final ☀️ — meaning every other empty square in the row MUST be 🌙!</p>
            <p><a class="mp-btn-primary" href="./sunmoon.html">Play 30 Free SunMoon Tango Boards →</a></p>
            """,
        ),
        (
            "linkedin-queens-unlimited-alternative.html",
            "Play Unlimited Queens Logic Puzzles Free (No 1-a-Day Lock) — CrownGrid",
            "Finished today's daily Queens grid in 45 seconds? Play 100 solver-verified unlimited CrownGrid star/queen placement puzzles free online—or download the 150-puzzle printable A4 PDF book.",
            """
            <h1>Play Unlimited Queens Logic Puzzles Free (Zero Daily Lockout)</h1>
            <p>If you finish the daily social-network <em>Queens</em> puzzle in under a minute and wish you had 20 more progressively harder boards with zero ads or login walls, <strong>CrownGrid</strong> gives you 100 mathematically verified unique-solution boards right in your browser.</p>
            <h2>Why Puzzle Fans Switch to CrownGrid</h2>
            <ul>
              <li><strong>100% Pure Deduction (Zero Guessing):</strong> Every 6×6, 7×7, 8×8, and 9×9 region board is verified by an exact solver to have one unique logical solution.</li>
              <li><strong>No 24-Hour Paywall or App Install:</strong> Play back-to-back Starter, Classic, Hard, and Master boards anytime—with right-click / tap <code>×</code> elimination markers and spoiler-free share cards.</li>
              <li><strong>Paper &amp; Airplane Offline Editions:</strong> Prefer solving with a pencil on a flight or iPad? Grab the 150-puzzle <em>CrownGrid &amp; PicGrid Cozy Compendium Vol. 1</em> printable A4 PDF + offline single-file HTML5 app for $16 once.</li>
            </ul>
            <p><a class="mp-btn-primary" href="./crowngrid.html">▶ Play 100 Free CrownGrid Queens Boards Now →</a></p>
            """,
        ),
        (
            "linkedin-tango-unlimited-alternative.html",
            "Play Unlimited Tango (Sun & Moon) Logic Grids Free — SunMoon",
            "Craving more daily Tango balance puzzles? Play 30 free solver-verified 6x6 & 8x8 SunMoon binary logic boards online with zero ads, zero login, and instant conflict hints.",
            """
            <h1>Play Unlimited Tango (Sun &amp; Moon) Balance Grids Online</h1>
            <p>Finished today's 6×6 <em>Tango</em> grid and want harder <code>=</code> / <code>×</code> chain deductions—including 8×8 Master boards? <strong>SunMoon</strong> lets you play 30 solver-verified binary balance grids back-to-back with zero ads or account signups.</p>
            <h2>Built for Crisp 2-Minute Flow</h2>
            <ul>
              <li><strong>6×6 Easy, 6×6 Classic &amp; 8×8 Master Tiers:</strong> Step smoothly from relaxing morning warmups to deep multi-row parity chains.</li>
              <li><strong>Guaranteed Unique Solutions:</strong> Every board is generated with constraint propagation + MRV backtracking so you never have to guess.</li>
              <li><strong>Offline Vault Available:</strong> Bundle all 210 printable A4 PDF logic mysteries, CrownGrid boards, and offline HTML5 arcade games in the $29 Complete Leisure Vault.</li>
            </ul>
            <p><a class="mp-btn-primary" href="./sunmoon.html">▶ Play Unlimited SunMoon Tango Grids Free →</a></p>
            """,
        ),
    ]
    for fname, gtitle, gdesc, gbody in guides:
        (DOCS / fname).write_text(
            render_shell(
                title=f"{gtitle} | Meloza Play",
                description=gdesc,
                canonical_path=f"/{fname}",
                body_html=f'<article class="prose">{gbody}</article>{store_banner_html("./")}',
            ),
            encoding="utf-8",
        )
        sitemap_urls.append(f"{BASE_URL}/{fname}")

    # 8. Instant Claim Page (AES-256-GCM WebCrypto decryption + localStorage Pro unlock)
    claim_body = """
    <div class="prose">
      <h1>Your Instant Download Is Ready</h1>
      <p>Thank you for supporting Meloza Play! Your printable PDF book &amp; offline interactive edition is being decrypted privately right inside your browser.</p>
      <div id="claim-status" style="margin:18px 0;padding:16px;border-radius:12px;background:#e6f4ee;border:1px solid #9bd1ba;color:#164e3b;font-weight:700;">
        Preparing your secure download...
      </div>
      <div id="claim-actions" style="display:none;margin-top:14px;">
        <button id="btn-redownload" class="mp-btn-primary">Download ZIP Again</button>
        <a class="mp-btn-ghost" href="./index.html" style="margin-left:10px;">Return to Daily Puzzles</a>
      </div>
      <p style="margin-top:20px;font-size:0.88rem;">Lost your download link or need help? Forward your Creem order receipt to <a href="mailto:support@meloza.app">support@meloza.app</a>.</p>
    </div>
    """
    claim_script = """
    <script>
    (async () => {
      const statusEl = document.getElementById("claim-status");
      const actionsEl = document.getElementById("claim-actions");
      const btnEl = document.getElementById("btn-redownload");
      try {
        const params = new URLSearchParams(window.location.search);
        const f = params.get("f");
        const k = params.get("k");
        const u = params.get("u") || "vault";
        const outName = params.get("n") || "Meloza-Play-Edition.zip";
        if (!f || !k) {
          statusEl.style.background = "#fef7e0";
          statusEl.style.color = "#7a5200";
          statusEl.textContent = "Missing download token. Please open the exact redirect URL from your completed Creem checkout.";
          return;
        }
        window.history.replaceState(null, "", window.location.pathname);
        try { localStorage.setItem("meloza_play_unlocked", u); } catch (_) {}

        const pad = "=".repeat((4 - (k.length % 4)) % 4);
        const b64 = (k + pad).replace(/-/g, "+").replace(/_/g, "/");
        const rawKey = Uint8Array.from(atob(b64), c => c.charCodeAt(0));

        const resp = await fetch("./downloads/" + encodeURIComponent(f));
        if (!resp.ok) throw new Error("Encrypted package fetch failed (" + resp.status + ")");
        const buf = new Uint8Array(await resp.arrayBuffer());
        const iv = buf.slice(0, 12);
        const data = buf.slice(12);

        const cryptoKey = await crypto.subtle.importKey("raw", rawKey, { name: "AES-GCM" }, false, ["decrypt"]);
        const decrypted = await crypto.subtle.decrypt({ name: "AES-GCM", iv }, cryptoKey, data);
        const blobUrl = URL.createObjectURL(new Blob([decrypted], { type: "application/zip" }));

        const trigger = () => {
          const a = document.createElement("a");
          a.href = blobUrl;
          a.download = outName;
          document.body.appendChild(a);
          a.click();
          a.remove();
        };
        trigger();
        statusEl.textContent = "✓ Decrypted & download started: " + outName + " (Pro supporter badge activated!)";
        actionsEl.style.display = "block";
        btnEl.onclick = trigger;
      } catch (err) {
        statusEl.style.background = "#fdecec";
        statusEl.style.color = "#8c1d18";
        statusEl.textContent = "Automatic decryption error: " + (err && err.message ? err.message : String(err));
      }
    })();
    </script>
    """
    (DOCS / "claim.html").write_text(
        render_shell(
            title="Your Instant Download — Meloza Play",
            description="Secure instant download for Meloza Play printable PDF books and offline puzzle apps.",
            canonical_path="/claim.html",
            body_html=claim_body,
            extra_scripts=claim_script,
            noindex=True,
        ),
        encoding="utf-8",
    )

    # 9. Compliance Pages (Terms, Privacy, Refund)
    legal_pages = [
        (
            "terms.html",
            "Terms of Service",
            """<h1>Terms of Service</h1>
            <p>Last updated: December 2026.</p>
            <p>Meloza Play provides free browser-based logic games and paid downloadable digital puzzle books (PDF &amp; offline HTML5 editions). Paid digital products grant a lifetime personal, non-commercial license for you and your household to print and play offline. Commercial redistribution or resale of our PDF books or puzzle datasets is prohibited.</p>
            <p>Contact: <a href="mailto:support@meloza.app">support@meloza.app</a></p>""",
        ),
        (
            "privacy.html",
            "Privacy Policy",
            """<h1>Privacy Policy</h1>
            <p>Last updated: December 2026.</p>
            <p>Meloza Play is privacy-first by design. Your game progress and daily streaks are stored strictly in your own browser's <code>localStorage</code> and never sent to any tracking server. Checkout and payment processing are handled securely by our Merchant of Record, Creem.io.</p>
            <p>Contact: <a href="mailto:support@meloza.app">support@meloza.app</a></p>""",
        ),
        (
            "refund.html",
            "Refund Policy",
            """<h1>Refund Policy</h1>
            <p>Last updated: December 2026.</p>
            <p>If you experience any technical issue downloading, opening, or printing your Meloza Play digital book or offline edition—or if you are not satisfied within 14 days of purchase—email <a href="mailto:support@meloza.app">support@meloza.app</a> with your Creem order ID and we will issue a full refund promptly.</p>""",
        ),
    ]
    for fname, ltitle, lbody in legal_pages:
        (DOCS / fname).write_text(
            render_shell(
                title=f"{ltitle} — Meloza Play",
                description=f"Meloza Play {ltitle}.",
                canonical_path=f"/{fname}",
                body_html=f'<article class="prose">{lbody}</article>',
            ),
            encoding="utf-8",
        )

    # 10. CNAME, robots.txt, IndexNow key, sitemap.xml
    (DOCS / "CNAME").write_text(CONFIG["host"] + "\n", encoding="utf-8")
    (DOCS / f"{CONFIG['indexNowKey']}.txt").write_text(CONFIG["indexNowKey"], encoding="utf-8")
    (DOCS / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nDisallow: /claim.html\nDisallow: /downloads/\n\n"
        f"User-agent: OAI-SearchBot\nAllow: /\n\n"
        f"User-agent: PerplexityBot\nAllow: /\n\n"
        f"User-agent: ClaudeBot\nAllow: /\n\n"
        f"Sitemap: {BASE_URL}/sitemap.xml\n",
        encoding="utf-8",
    )
    llms_txt = (
        f"# Meloza Play ({BASE_URL})\n\n"
        "> Free browser-based Daily Logic Puzzle Quartet (ClueGrid deductive mysteries, CrownGrid star/queen placement, SunMoon Tango binary grids, and PicGrid nonograms) — 100% mathematically verified unique solutions, zero ads, spoiler-free emoji share cards, plus printable A4 PDF puzzle books & offline HTML5 editions.\n\n"
        "## Play Free Online\n"
        f"- [Daily Quartet Arcade]({BASE_URL}/)\n"
        f"- [ClueGrid Logic Mysteries]({BASE_URL}/cluegrid.html)\n"
        f"- [CrownGrid Queens Puzzles]({BASE_URL}/crowngrid.html)\n"
        f"- [SunMoon Tango Logic Grids]({BASE_URL}/sunmoon.html)\n"
        f"- [Unlimited Queens Alternative]({BASE_URL}/linkedin-queens-unlimited-alternative.html)\n"
        f"- [Unlimited Tango Alternative]({BASE_URL}/linkedin-tango-unlimited-alternative.html)\n"
        f"- [PicGrid Nonogram Pixel Art]({BASE_URL}/picgrid.html)\n"
        f"- [Printable PDF Puzzle Books & Offline Vault]({BASE_URL}/books.html)\n\n"
        "## Printable Books & Offline Editions (One-Time via Creem)\n"
        f"- **ClueGrid Mystery Book Vol. 1 ($14)**: {CONFIG['products']['cluegrid_vol1']['url']}\n"
        f"- **CrownGrid & PicGrid Cozy Compendium Vol. 1 ($16)**: {CONFIG['products']['compendium_vol1']['url']}\n"
        f"- **Meloza Play Complete Leisure Vault — 210 Puzzles + Offline Arcade ($29)**: {CONFIG['products']['vault_v1']['url']}\n"
    )
    (DOCS / "llms.txt").write_text(llms_txt, encoding="utf-8")
    today_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sm_entries = "\n".join(
        f"  <url><loc>{html.escape(u)}</loc><lastmod>{today_iso}</lastmod></url>"
        for u in sitemap_urls
    )
    (DOCS / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm_entries}\n</urlset>\n',
        encoding="utf-8",
    )

    print(
        json.dumps(
            {
                "ok": True,
                "indexedUrls": len(sitemap_urls),
                "htmlFiles": len(list(DOCS.rglob("*.html"))),
                "encFiles": [p.name for p in (DOCS / "downloads").glob("*.enc")],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    build_all()
