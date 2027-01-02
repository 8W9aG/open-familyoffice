"""Test whether thematic fund holdings foretell a firm's first role disclosure (#5258).

The plan on #5258 fixed the cohorts, the outcome and the models before any score existed.
``fund_theme_rules.py`` holds the rules. The study reads no return.

Usage::

    uv run python scripts/fund_theme_study.py label
    uv run python scripts/fund_theme_study.py prepare --year 2022
    uv run python scripts/fund_theme_study.py sample
    uv run python scripts/fund_theme_study.py fit --theme ai
    uv run python scripts/fund_theme_study.py report

``label`` counts the role sentences of every 10-K once. ``prepare`` joins a cohort to its
firms' 10-Ks, and each year can run beside the others. ``sample`` draws the labels to read by
hand. ``fit`` runs one theme. ``report`` writes :data:`OUT`.
"""

from __future__ import annotations

import argparse
import gzip
import json
import pickle
import random
import sys
from collections.abc import Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from datetime import date
from itertools import repeat
from multiprocessing import get_context
from pathlib import Path
from typing import Any

import numpy as np
from labinacan.progress import Progress

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fund_theme_cohorts as cohorts  # noqa: E402  (a script beside this one)
import fund_theme_rules as rules  # noqa: E402  (a script beside this one)
from fund_theme_cohorts import Cohort, sector  # noqa: E402  (a script beside this one)
from fund_theme_data import WORK  # noqa: E402  (a script beside this one)

OUT = ROOT / "docs" / "analyses" / "fund-theme-disclosure.jsonl"
YEARS = 2  # how long after the cohort's day a first role may come
RARE = 20  # an industry with fewer firms in a cohort joins the rest
COLUMNS = tuple(f"{n:02d}" for n in range(100))  # the two-digit industries, in one order


@dataclass(frozen=True)
class Table:
    """One cohort and theme, one row a firm that can still disclose a first role.

    Attributes:
        place: Each firm's position in the cohort.
        firm: Each firm's CIK.
        truth: Whether a first role followed.
        strict: Whether one followed with :data:`fund_theme_rules.STRICT_SENTENCES` sentences.
        held: Whether a theme fund held it.
        base: Industry flags and the log of the market weight.
        text: The theme's mentions, the section's length and its likeness to held firms'.
        counts: The firms lost at each step.
    """

    place: np.ndarray
    firm: np.ndarray
    truth: np.ndarray
    strict: np.ndarray
    held: np.ndarray
    base: np.ndarray
    text: np.ndarray
    counts: dict[str, int]


def later(day: date, years: int = YEARS) -> str:
    """The end of a cohort's outcome window.

    Args:
        day: The cohort's day.
        years: The window's length.

    Returns:
        The day after the window's last, in ISO form, to compare with an acceptance time.
    """
    return date(day.year + years + 1, 1, 1).isoformat()


def reading(work: Path, cik: int, name: str) -> list[dict[str, Any]]:
    """A company's 10-Ks with their labels, oldest first.

    Args:
        work: The work folder.
        cik: The company.
        name: Its name at the SEC.

    Returns:
        Each 10-K's acceptance time, Item 1, mentions and number of role sentences.
    """
    found = json.loads(gzip.decompress((work / "texts" / f"{cik}.json.gz").read_bytes()))
    for filing in found:
        item = filing["business"]
        if item:
            named = {t: rules.mentions(item, t) for t in rules.THEMES}
            filing["mentions"] = named
            filing["roles"] = {t: len(rules.role_sentences(item, t, name)) if named[t] else 0
                               for t in rules.THEMES}  # fmt: skip
    return sorted(found, key=lambda f: f["accepted"])


def label(jobs: int) -> None:
    """Label every company's 10-Ks once, so that the cohorts share them.

    Args:
        jobs: How many processes to use.
    """
    names: dict[int, str] = {}
    for day in cohorts.COHORTS:  # the newest name wins
        cohort = cohorts.build(WORK, day)
        names |= dict(zip(cohort.ciks, cohort.names, strict=True))
    read = [c for c in names if (WORK / "texts" / f"{c}.json.gz").is_file()]
    bar = Progress("companies labelled", len(read))
    out = {}
    with ProcessPoolExecutor(jobs, mp_context=get_context("spawn")) as pool:
        done = pool.map(reading, repeat(WORK), read, [names[c] for c in read], chunksize=20)
        for cik, filings in zip(read, done, strict=True):
            out[cik] = filings
            bar.step()
    (WORK / "labels.pkl").write_bytes(pickle.dumps(out))


def outcome(filings: Sequence[Mapping[str, Any]], day: date, theme: str) -> str | int:
    """The most role sentences of a 10-K in the window, or why the firm isn't counted.

    Args:
        filings: The firm's 10-Ks, oldest first (:func:`reading`).
        day: The cohort's day.
        theme: The theme.

    Returns:
        The number, or "no earlier 10-K", "role already" or "no later 10-K".
    """
    start = date(day.year + 1, 1, 1).isoformat()
    sound = [f for f in filings if f["business"]]
    before = [f for f in sound if f["accepted"] < start]
    after = [f for f in sound if start <= f["accepted"] < later(day)]
    if not before:
        return "no earlier 10-K"
    if any(f["roles"][theme] >= rules.ROLE_SENTENCES for f in before):
        return "role already"
    if not after:
        return "no later 10-K"
    return max(int(f["roles"][theme]) for f in after)


def percentile(values: np.ndarray) -> np.ndarray:
    """Each value's place among them, from 0 to 1. Equal values share their mean place.

    Args:
        values: The values.

    Returns:
        The places.
    """
    _, where, count = np.unique(values, return_inverse=True, return_counts=True)
    top = np.cumsum(count)
    out: np.ndarray = ((top - count + top - 1) / 2)[where] / max(len(values) - 1, 1)
    return out


def table(cohort: Cohort, filings: Sequence[list[dict[str, Any]] | None], theme: str,
          like: np.ndarray) -> Table:  # fmt: skip
    """Join a cohort's firms to their outcomes.

    Args:
        cohort: The cohort.
        filings: Each firm's 10-Ks, in the cohort's order.
        theme: The theme.
        like: Each firm's text likeness to the held firms' texts.

    Returns:
        The table.
    """
    counts: dict[str, int] = {"companies": len(cohort.ciks)}
    place, said, text = [], [], []
    start = date(cohort.day.year + 1, 1, 1).isoformat()
    for n, found in enumerate(filings):
        result = "not read" if found is None else outcome(found, cohort.day, theme)
        if isinstance(result, str):
            counts[result] = counts.get(result, 0) + 1
            continue
        last = [f for f in found or [] if f["business"] and f["accepted"] < start][-1]
        place.append(n)
        said.append(result)
        text.append([np.log1p(last["mentions"][theme]), np.log(len(last["business"]))])
    where = np.array(place, dtype=int)
    industries = [sector(cohort.sic[n]) for n in place]
    # A rare industry gets no flag of its own, because a few firms can't show its rate.
    common = [i for i in sorted(set(industries)) if industries.count(i) >= RARE]
    flags = np.array([[float(i == c) for c in COLUMNS] for i in industries])
    flags[:, [c not in common for c in COLUMNS]] = 0.0
    size = np.log(cohort.market[where])
    return Table(
        place=where,
        firm=np.array([cohort.ciks[n] for n in place]),
        truth=np.array(said) >= rules.ROLE_SENTENCES,
        strict=np.array(said) >= rules.STRICT_SENTENCES,
        held=cohort.held[theme][where],
        base=np.column_stack([flags, size]),
        text=np.column_stack([np.array(text), percentile(like[where])]),
        counts=counts,
    )


def alike(texts: Sequence[str | None], held: np.ndarray) -> np.ndarray:
    """Each firm's text likeness to the texts of the firms that a theme's funds hold.

    Args:
        texts: Each firm's last Item 1, or None.
        held: Whether a theme fund holds the firm.

    Returns:
        The cosine with the held firms' mean tf-idf vector. A held firm leaves itself out.
    """
    from sklearn.feature_extraction.text import TfidfVectorizer

    words = TfidfVectorizer(sublinear_tf=True, min_df=5, max_df=0.5, stop_words="english",
                            token_pattern=r"[A-Za-z]{2,}",  # noqa: S106 (a pattern)
                            dtype=np.float32)  # fmt: skip
    matrix = words.fit_transform([t or "" for t in texts])
    whole = np.asarray(matrix[held].sum(axis=0)).ravel()
    dot, own = matrix @ whole, np.asarray(matrix.multiply(matrix).sum(axis=1)).ravel()
    dot = dot - np.where(held, own, 0.0)
    norm = np.sqrt(
        np.clip(whole @ whole - np.where(held, 2 * (matrix @ whole) - own, 0.0), 0, None)
    )
    out: np.ndarray = np.divide(dot, norm, out=np.zeros_like(dot), where=norm > 0)
    return out


def prepare(year: int) -> dict[str, Table]:
    """Build a cohort and its two tables, and keep them.

    Args:
        year: The cohort's year.

    Returns:
        The tables by theme.
    """
    day = next(d for d in cohorts.COHORTS if d.year == year)
    cohort = cohorts.build(WORK, day)
    labels = pickle.loads((WORK / "labels.pkl").read_bytes())  # noqa: S301 (our own file)
    found = [labels.get(cik) for cik in cohort.ciks]
    start = date(year + 1, 1, 1).isoformat()
    last = [
        [f["business"] for f in fs or [] if f["business"] and f["accepted"] < start] for fs in found
    ]
    texts = [t[-1] if t else None for t in last]
    tables = {t: table(cohort, found, t, alike(texts, cohort.held[t])) for t in rules.THEMES}
    firsts = {t: [first_role(fs, n, day, t) for fs, n in zip(found, cohort.names, strict=True)]
              for t in rules.THEMES}  # fmt: skip
    (WORK / f"ready-{year}.pkl").write_bytes(pickle.dumps((cohort, tables, firsts)))
    return tables


def first_role(filings: Sequence[Mapping[str, Any]] | None, name: str, day: date,
               theme: str) -> dict[str, Any] | None:  # fmt: skip
    """What a reader needs to check a firm's label.

    Args:
        filings: The firm's 10-Ks.
        name: The firm's name.
        day: The cohort's day.
        theme: The theme.

    Returns:
        The first 10-K in the window with a role and its sentences, or the last one in the
        window that names the theme with no role. None when neither exists.
    """
    if filings is None or isinstance(outcome(filings, day, theme), str):
        return None
    start = date(day.year + 1, 1, 1).isoformat()
    window = [f for f in filings if f["business"] and start <= f["accepted"] < later(day)]
    roles = [f for f in window if f["roles"][theme] >= rules.ROLE_SENTENCES]
    named = [f for f in window if f["mentions"][theme]]
    if not roles and not named:
        return None
    filing = roles[0] if roles else named[-1]
    item = filing["business"]
    said = rules.role_sentences(item, theme, name) if roles else [
        s for s in rules.sentences(item) if rules.mentions(s, theme)]  # fmt: skip
    return {"name": name, "accession": filing["accession"], "role": bool(roles),
            "sentences": [s[:400] for s in said[:4]]}  # fmt: skip


def sample(number: int = 30) -> None:
    """Draw labels to read by hand: for each theme, firms with a first role and firms without.

    Args:
        number: How many of each.
    """
    rng = random.Random(5258)  # noqa: S311 (a sample, not a secret)
    lines = []
    for theme in rules.THEMES:
        every = []
        for day in cohorts.COHORTS:
            _, _, firsts = pickle.loads((WORK / f"ready-{day.year}.pkl").read_bytes())  # noqa: S301 (our own file)
            every += [f for f in firsts[theme] if f]
        seen = {f["accession"]: f for f in every}
        for role in (True, False):
            group = [f for _, f in sorted(seen.items()) if f["role"] is role]
            lines += [{"theme": theme, **f} for f in rng.sample(group, min(number, len(group)))]
    (WORK / "sample.jsonl").write_text("".join(json.dumps(line) + "\n" for line in lines))
    print(f"{len(lines)} labels to read in {WORK / 'sample.jsonl'}")


def rounded(value: Any) -> Any:
    """A result with its fractions cut to five places, so that the file stays small.

    Args:
        value: A number, or a list or a mapping of results.

    Returns:
        The same shape.
    """
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return round(value, 5) if isinstance(value, float) else value


def main() -> None:
    """Run one step."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("label", "prepare", "sample", "fit", "report"))
    parser.add_argument("--year", type=int)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--theme", choices=rules.THEMES)
    args = parser.parse_args()
    if args.step == "label":
        label(args.jobs)
    elif args.step == "prepare":
        for theme, found in prepare(args.year).items():
            print(
                f"{args.year} {theme}: {found.truth.sum()} roles of {len(found.truth)}",
                found.counts,
            )
    elif args.step == "sample":
        sample()
    elif args.step == "fit":
        import fund_theme_fit as fit  # the models need this file's tables

        ready = {}
        for day in cohorts.COHORTS:
            cohort, tables, _ = pickle.loads((WORK / f"ready-{day.year}.pkl").read_bytes())  # noqa: S301 (our own file)
            ready[day.year] = (cohort, tables)
        (WORK / f"fit-{args.theme}.json").write_text(json.dumps(fit.run(ready, args.theme)))
    else:
        found = [json.loads((WORK / f"fit-{t}.json").read_text()) for t in rules.THEMES]
        OUT.write_text("".join(json.dumps(rounded(f)) + "\n" for f in found))


if __name__ == "__main__":
    # The kept tables name their class by this module, and not by "__main__".
    import fund_theme_study

    fund_theme_study.main()
