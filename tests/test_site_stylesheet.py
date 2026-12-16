"""The site's stylesheet styles Markdown in a ``prose`` block (#3297).

The pages put their Markdown in ``prose dark:prose-invert`` blocks: ticker reports,
literature reviews, papers and analyses. Those rules come from Tailwind's typography
plugin. The Play CDN loaded it, and the standalone CLI loads it only when the config asks.
This test builds the stylesheet as ``make css`` does, with the real CLI, which the first
run downloads to the cache.
"""

from pathlib import Path

from labinacan.config import config
from labinacan.site.css import accent_colours, build


def test_the_stylesheet_has_prose_rules_for_light_and_dark(tmp_path):
    site = tmp_path / "dist"
    site.mkdir()
    page = '<article class="prose dark:prose-invert"><h2>A</h2><ul><li>b</li></ul></article>'
    (site / "index.html").write_text(page)
    cache = Path.home() / ".cache" / config().command / "tailwind"
    sheet = build(site, cache, accent_colours()).read_text()
    assert ".prose{" in sheet
    assert ".dark\\:prose-invert{" in sheet
