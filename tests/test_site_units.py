"""The units' pages that open_familyoffice/site/site.py adds to the site."""

# Reads data: site

from pathlib import Path

from jinja2 import Environment, FileSystemLoader
from labinacan.progress import QUIET_ENV
from labinacan.site import build as site_build

from open_familyoffice.graph.graphs import MACRO
from open_familyoffice.site import site, writeup
from open_familyoffice.site_parts import stages as site_stages
from tests.test_units import DATASET, FUTURE, OPTION, STRATEGY, TICKER, _write, root  # noqa: F401  (root is a fixture)

TEMPLATES = Path(__file__).parents[1] / "templates"


def test_each_kind_has_an_index_page_and_each_unit_a_page(root, tmp_path):  # noqa: F811
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    pages = ("datasets/index.html", "datasets/prices.html", "tickers/AAA.html",
             "strategies/pair.html", "portfolios/mix.html", "portfolios/index.html")  # fmt: skip
    for page in pages:
        assert (out / page).is_file(), page
    ticker = (out / "tickers" / "AAA.html").read_text()
    assert '<span class="font-mono text-3xl font-semibold tracking-tight">AAA</span>' in ticker
    assert 'href="../datasets/prices.html"' in ticker  # where it comes from
    assert (
        'href="../strategies/hold-a.html"' in ticker and 'href="../portfolios/mix.html"' in ticker
    )
    assert 'href="../portfolios/mix.html"' in (out / "strategies" / "pair.html").read_text()
    assert "25.0%" in (out / "portfolios" / "mix.html").read_text()


def test_a_dataset_shows_its_survivorship_and_a_ticker_its_venue_regulation(root, tmp_path):  # noqa: F811
    _write(root, "datasets", "dead", DATASET.replace("survivorship: free", "survivorship: biased"))
    _write(root, "datasets", "odd", DATASET.replace("survivorship: free", "survivorship: unknown")
           .replace("publish: raw", "publish: derived"))  # fmt: skip
    _write(root, "datasets", "shut", DATASET.replace("publish: raw", "publish: none"))
    _write(
        root,
        "tickers",
        "OFF",
        TICKER.format(symbol="O").replace("regulated: true", "regulated: false"),
    )
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    datasets = out / "datasets"
    assert "Free: it keeps delisted" in (datasets / "prices.html").read_text()
    assert "Biased: it drops delisted assets" in (datasets / "dead.html").read_text()
    assert "Unknown: the provider" in (datasets / "odd.html").read_text()
    assert "Its values: its terms let this site show" in (datasets / "prices.html").read_text()
    assert "Only results derived from it" in (datasets / "odd.html").read_text()
    assert "Nothing yet: its terms are unread" in (datasets / "shut.html").read_text()
    assert "An exchange, regulated" in (out / "tickers" / "AAA.html").read_text()
    assert "An exchange, not regulated" in (out / "tickers" / "OFF.html").read_text()


def test_a_long_tag_is_cut_and_its_tooltip_has_the_full_text():
    env = Environment(loader=FileSystemLoader(TEMPLATES), autoescape=True)
    words = 'A "very" long venue ' * 10
    span = str(env.get_template("_units.html").module.pill(words))
    assert 'class="max-w-[18rem] truncate ' in span  # the ellipsis, at a fixed width
    quoted = words.replace('"', "&#34;")
    assert f'title="{quoted}">{quoted}</span>' in span


def test_a_tickers_chip_and_its_tag_in_the_index_have_the_venue_as_a_tooltip(root, tmp_path):  # noqa: F811
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    chip = 'title="Tradable on An exchange">Tradable on An exchange</span>'
    assert chip in (out / "tickers" / "AAA.html").read_text()
    assert 'title="An exchange">An exchange</span>' in (out / "tickers/index.html").read_text()


def test_a_strategy_page_shows_its_parameters_only_when_it_has_some(root, tmp_path):  # noqa: F811
    _write(
        root,
        "strategies",
        "pp",
        STRATEGY.format(tickers="AAA") + "parameters:\n  lookback: 20\n  hedge: true\n",
    )
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    page = (out / "strategies" / "pp.html").read_text()
    assert "Parameters" in page
    assert (
        '<span class="font-mono">lookback = 20</span>, <span class="font-mono">hedge = True</span>'
        in page
    )
    assert "Parameters" not in (out / "strategies" / "pair.html").read_text()


def test_a_future_shows_its_contract_and_an_option_its_chain(root, tmp_path):  # noqa: F811
    _write(root, "tickers", "ES", FUTURE)
    _write(root, "tickers", "ES-opt", OPTION.format(market="futures options", underlying="ES"))
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    future = (out / "tickers" / "ES.html").read_text()
    assert "× 50.0, expiring in H, M, U, Z." in future
    assert "Roll: 5 days before expiry, to the next quarterly contract" in future
    assert "The roll's day: days before expiry. Past prices at a roll: ratio-adjusted." in future
    assert "Options on" not in future
    option = (out / "tickers" / "ES-opt.html").read_text()
    assert 'href="../tickers/ES.html"' in option and ", american, × 100.0" in option
    assert "Contract" not in option and "Contract" not in (out / "tickers" / "AAA.html").read_text()


def test_an_unadjusted_future_says_each_roll_is_a_jump(root, tmp_path):  # noqa: F811
    _write(root, "tickers", "ES", FUTURE.replace("adjustment: ratio", "adjustment: none"))
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    page = (out / "tickers" / "ES.html").read_text()
    assert "Past prices at a roll: not adjusted, so each roll is a jump." in page


def test_the_top_bar_has_no_graphs_or_changelog_and_the_footer_links_the_changelog(root, tmp_path):  # noqa: F811
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    page = (out / "tickers" / "index.html").read_text()
    top, foot = page.split("</header>")[0], page.split("<footer")[-1]
    assert ">Graphs</a>" not in top and ">Changelog</a>" not in top
    assert 'href="../changelog.html">Changelog</a>' in foot
    # The tickers page links the graph over every ticker (#572), and the paper's first build.
    assert 'href="../graph/index.html">the dependency graph over every ticker</a>' in page
    assert f'href="../graphs/{MACRO.name}.html">{MACRO.name}</a>' in page
    assert "graphs/" not in (out / "datasets" / "index.html").read_text().split("</header>")[-1]


def test_every_page_has_the_units_in_its_top_bar(root, tmp_path):  # noqa: F811
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    for page in ("index.html", "tickers/AAA.html", "changelog.html"):
        html = (out / page).read_text()
        prefix = "../" if "/" in page else ""
        for kind, title in site.TITLES.items():
            assert f'href="{prefix}{kind}/index.html" class=' in html and f">{title}</a>" in html


def test_an_empty_kind_says_it_has_none_yet(tmp_path):
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(tmp_path / "none"),))
    assert "No strategies yet." in (out / "strategies" / "index.html").read_text()


def test_the_command_line_builds_with_the_units_section(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))  # not the real cache
    seen = {}
    out = tmp_path / "site"
    index = out / "research" / "literature" / "index.html"
    index.parent.mkdir(parents=True)
    index.write_text("blob/main/docs/literature/README.md", encoding="utf-8")
    written: list[str] = []
    monkeypatch.setattr(site.literature, "write_index", lambda: written.append("lit"))
    monkeypatch.setattr(site.paper_index, "write_index", lambda: written.append("papers"))
    monkeypatch.setattr(site.build, "main", lambda argv, sections: seen.update(a=argv, s=sections))
    site.main(["--output-dir", str(out)])
    assert seen["a"] == ["--output-dir", str(out)]
    assert len(seen["s"]) == len(site_stages.BUILD_STAGES)
    assert written == ["lit", "papers"]
    assert index.read_text(encoding="utf-8") == "tree/main/docs/literature"
    assert site_stages.output_dir(None) == Path("dist")


def test_each_section_of_the_build_reads_the_store_of_the_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))  # not the real cache
    monkeypatch.setenv(site.STORE_ENV, str(tmp_path / "store"))
    stores, ran = {}, []

    def fake(name):
        def make(store):
            stores[name] = store
            return lambda render: ran.append(name)

        return make

    def build(argv, sections):
        for section in sections:
            section(None)

    monkeypatch.setattr(site.literature, "LITERATURE", tmp_path / "missing")
    monkeypatch.setattr(site.paper_index, "PAPERS", tmp_path / "missing")
    monkeypatch.setattr(site.literature, "patch_source_link", lambda out: None)
    monkeypatch.setattr(site, "units_section", fake("units"))
    monkeypatch.setattr(site, "graphs_section", fake("graphs"))
    monkeypatch.setattr(site.zoom, "section", lambda render: ran.append("zoom"))
    monkeypatch.setattr(site.path_sweep, "section", lambda render: ran.append("sweep"))
    monkeypatch.setattr(site.build, "main", build)
    site.main([])
    assert stores == {"units": tmp_path / "store", "graphs": tmp_path / "store"}
    assert ran == ["units", "graphs", "zoom", "sweep"]


def test_main_skips_literature_index_when_folder_is_absent(monkeypatch, tmp_path):
    called: list[str] = []
    monkeypatch.setattr(site.literature, "LITERATURE", tmp_path / "missing")
    monkeypatch.setattr(site.literature, "write_index", lambda: called.append("lit"))
    monkeypatch.setattr(site.paper_index, "PAPERS", tmp_path / "missing_papers")
    monkeypatch.setattr(site.paper_index, "write_index", lambda: called.append("papers"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    monkeypatch.setattr(site.build, "main", lambda argv, sections: None)
    site.main(["--output-dir", str(tmp_path / "out")])
    assert called == []


def test_the_about_page_describes_each_kind_and_links_to_its_index(tmp_path):
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(tmp_path / "none"),))
    about = (out / "about.html").read_text()
    for kind, title in site.TITLES.items():
        assert f'href="{kind}/index.html">{title}</a></dt>' in about
    assert 'href="about.html" class=' in (out / "index.html").read_text()  # in the top bar


def test_the_module_runs_as_a_script(monkeypatch, tmp_path):
    # `make build` runs `python -m open_familyoffice.site.site`.
    import sys

    seen = {}
    monkeypatch.setenv("XDG_CACHE_HOME", str(Path(tmp_path) / "cache"))
    monkeypatch.setattr(site_build, "main", lambda argv, sections: seen.update(s=sections))
    monkeypatch.setattr(sys, "argv", ["site"])
    monkeypatch.delitem(sys.modules, "open_familyoffice.site.site", raising=False)
    # Find the module with the plain path finder. `make test BASE` puts a changed site.py on
    # pytest's command line. Then pytest's import hook claims the module, and run_module can't
    # read its code from that hook (#4446).
    import importlib.machinery

    import open_familyoffice.site as package

    name = "open_familyoffice.site.site"
    spec = importlib.machinery.PathFinder.find_spec(name, list(package.__path__))
    code = spec.loader.get_code(name)
    exec(code, {"__name__": "__main__", "__file__": spec.origin, "__package__": package.__name__})  # noqa: S102
    assert len(seen["s"]) == 5  # four sections and the marker of labinacan's own


def test_every_page_carries_fred_s_notice_and_terms(root, tmp_path):  # noqa: F811
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    for page in ("datasets/index.html", "strategies/pair.html", "about.html"):
        text = (out / page).read_text()
        assert (
            "This product uses the FRED® API but is not endorsed or certified by the "
            "Federal Reserve Bank of St. Louis." in text
        ), page
        assert 'href="https://fred.stlouisfed.org/docs/api/terms_of_use.html"' in text
        override = "main .overflow-x-auto { content-visibility: visible; }"
        assert override in text, page
        assert text.index("content-visibility: auto") < text.index(override), page


def test_writeup_escapes_raw_html_keeps_tables_and_runs_redaction(tmp_path, monkeypatch):
    folder = tmp_path / "strategies"
    folder.mkdir()
    (folder / "demo.md").write_text(
        "Intro <script>alert(1)</script>\n\n| A | B |\n| - | - |\n| 1 | 2 |\n",
        encoding="utf-8",
    )
    seen: list[str] = []

    def fake_redact(text: str) -> str:
        seen.append(text)
        return text.replace("Intro", "Redacted")

    monkeypatch.setattr(writeup, "redact_text", fake_redact)
    parts = writeup.render(tmp_path, "strategies", "demo")
    rendered = parts["writeup"]
    assert rendered is not None and parts["brief"] is None
    assert len(seen) == 1
    assert "Redacted" in rendered
    assert "<script>" not in rendered
    assert "&lt;script&gt;" in rendered
    assert "<table>" in rendered


def test_each_section_says_its_stage_and_a_last_line_marks_labinacans(capsys, monkeypatch):
    # The build was silent for 10 minutes before "Wrote N pages" (#2803).
    monkeypatch.delenv(QUIET_ENV, raising=False)
    ran: list[str] = []
    sections = site_stages.staged(("one", "two", "theirs"), (lambda r: ran.append(f"1 {r}"),
                                                       lambda r: ran.append(f"2 {r}")))  # fmt: skip
    assert len(sections) == 3
    for section in sections:
        section("render")
    assert ran == ["1 render", "2 render"]
    assert capsys.readouterr().err.splitlines() == ["[1/3] one", "[2/3] two", "[3/3] theirs"]


def test_as_many_stages_as_sections_adds_no_marker(capsys, monkeypatch):
    monkeypatch.delenv(QUIET_ENV, raising=False)
    ran: list[int] = []
    sections = site_stages.staged(("only",), (lambda r: ran.append(1),))
    assert len(sections) == 1
    sections[0](None)
    assert ran == [1] and capsys.readouterr().err == "[1/1] only\n"


def test_stages_that_do_not_fit_the_sections_are_refused():
    import pytest

    section = lambda r: None  # noqa: E731
    with pytest.raises(ValueError, match="3 stages for 1 sections"):
        site_stages.staged(("a", "b", "c"), (section,))
    with pytest.raises(ValueError, match="1 stages for 2 sections"):
        site_stages.staged(("a",), (section, section))


def test_the_unit_pages_count_each_unit_in_a_progress_line(root, tmp_path, monkeypatch, capsys):  # noqa: F811
    # A line a minute in a log, with how many unit pages are written of all (#2803).
    monkeypatch.delenv(QUIET_ENV, raising=False)
    counted: list[tuple[str, int]] = []
    real = site.Progress

    def spy(what, total):
        progress = real(what, total, interval=0.0, tty=False)
        counted.append((what, total))
        return progress

    monkeypatch.setattr(site, "Progress", spy)
    site_build.build(tmp_path / "dist", templates=TEMPLATES, sections=(site.units_section(root),))
    units = sum(len(getattr(site.load(root), k)) for k in site.KINDS)
    assert counted == [("unit pages written", units)]
    lines = [x for x in capsys.readouterr().err.splitlines() if x.startswith("unit pages written")]
    assert len(lines) == units and lines[-1].startswith(f"unit pages written: {units}/{units}")
