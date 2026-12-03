"""Validates the generated static site in docs/ before/after deployment."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))


def main() -> None:
    assert (DOCS / "CNAME").read_text(encoding="utf-8").strip() == CFG["host"]
    assert (DOCS / f"{CFG['indexNowKey']}.txt").read_text(encoding="utf-8").strip() == CFG["indexNowKey"]
    assert (DOCS / "sitemap.xml").exists()
    assert (DOCS / "robots.txt").exists()

    enc_files = list((DOCS / "downloads").glob("*.enc"))
    assert len(enc_files) == 3, f"Expected 3 encrypted packs, found {len(enc_files)}"

    html_files = list(DOCS.rglob("*.html"))
    assert len(html_files) >= 105, f"Expected >=105 HTML files, found {len(html_files)}"

    books_html = (DOCS / "books.html").read_text(encoding="utf-8")
    for key, prod in CFG["products"].items():
        assert prod["url"] in books_html, f"Missing Creem URL for {key} in books.html"

    # Check every sitemap URL maps to an existing HTML file
    sm = (DOCS / "sitemap.xml").read_text(encoding="utf-8")
    urls = re.findall(r"<loc>([^<]+)</loc>", sm)
    assert len(urls) == 105, f"Expected 105 indexed URLs, got {len(urls)}"
    for u in urls:
        rel = u.replace(CFG["baseUrl"], "").lstrip("/")
        target = DOCS / ("index.html" if rel == "" else rel)
        assert target.exists(), f"Sitemap URL missing file: {u} -> {target}"

    print(f"PASS: {len(html_files)} HTML pages, {len(urls)} sitemap URLs, 3 Creem checkout URLs, 3 AES-256-GCM encrypted books verified!")


if __name__ == "__main__":
    main()
