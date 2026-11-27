# This project's sources

The `single-source-of-truth` skill reads this file. It lists where each definition lives. Add a row when a unit or a definition first gets code.

## Where definitions live

| Concept | Source |
| --- | --- |
| The project's name, package, URLs and team | `[project]` and `[tool.labinacan]` in `pyproject.toml`, read by `labinacan/config.py` |
| The brand: the mark's cells and colours, and the accent | `[tool.labinacan.brand]` in `pyproject.toml` |
| Every page's site-wide values | `labinacan/site/build.py` (`build`) |
| The packages, generated files and other script values | `scripts/repo_config.py` |

When they first get code, each of these has one home in `open_familyoffice/`, and every other file imports it:

- each metric's formula, such as Sortino, Sharpe, drawdown and CVaR.
- the list of markets and horizons.
- each cost model and each tax regime.
- the registry of datasets.

## Copies that must exist

A test of a copy goes beside the test of what it copies, in `tests/`.
