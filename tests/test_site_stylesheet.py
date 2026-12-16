"""The site's stylesheet styles Markdown in a ``prose`` block (#3297).

The pages put their Markdown in ``prose dark:prose-invert`` blocks: ticker reports,
literature reviews, papers and analyses. Those rules come from Tailwind's typography
plugin. The Play CDN loaded it, and the standalone CLI loads it only when the config asks.
The tests refuse a download that leaves its host, so this test checks the config that
``make css`` gives the CLI. labinacan's own tests build a stylesheet with the real CLI.
"""

from labinacan.site.css import accent_colours, config


def test_the_stylesheet_config_loads_the_typography_plugin():
    assert 'require("@tailwindcss/typography")' in config(["classes.txt"], accent_colours())
