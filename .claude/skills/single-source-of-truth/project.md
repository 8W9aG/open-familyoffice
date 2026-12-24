# This project's sources

The `single-source-of-truth` skill reads this file. It lists where each definition lives. Add a row when a unit or a definition first gets code.

## Where definitions live

| Concept | Source |
| --- | --- |
| The project's name, package, URLs and team | `[project]` and `[tool.labinacan]` in `pyproject.toml`, read by `labinacan/config.py` |
| The brand: the mark's cells and colours, and the accent | `[tool.labinacan.brand]` in `pyproject.toml` |
| Every page's site-wide values | `labinacan/site/build.py` (`build`) |
| The packages, generated files and other script values | `scripts/repo_config.py` |
| The kinds of unit, the markets, the horizons, the dataset access levels and the strategy statuses | `open_familyoffice/units.py` (`KINDS`, `MARKETS`, `HORIZONS`, `ACCESS`, `STATUSES`) |
| The units themselves | one YAML file each in `registry/`, read by `open_familyoffice/units.py` |
| The site's top bar | `templates/base.html` |
| When a horizon is due | `open_familyoffice/schedule.py` |
| The lifecycle statuses, and the rule on a portfolio's strategies | `open_familyoffice/units.py` (`PRELIVE`, `LIVE`, `RETIRED`, `_lifecycle`) |
| The statuses whose data the tick pulls | `open_familyoffice/tick.py` (`ACTIVE`) |
| Each dataset's fetcher | `open_familyoffice/data/markets/fetchers.py` (`FETCHERS`) |
| The files on the Modal Volume | `open_familyoffice/store/store.py` |
| The Modal app, its schedule and its Volume | `scripts/modal_app.py` |

When they first get code, each of these has one home in `open_familyoffice/`, and every other file imports it:

- each metric's formula, such as Sortino, Sharpe, drawdown and CVaR.
- each cost model and each tax regime.

## Copies that must exist

A test of a copy goes beside the test of what it copies, in `tests/`.
