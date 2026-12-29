# Open Family Office

A financial strategy research hub for well tested risk return strategies over multiple horizons and markets utilising a variety of techniques

Open Family Office started from [labinacan-template](https://github.com/8W9aG/labinacan-template). Its site, papers, posts, literature review and brand come from the [labinacan](https://pypi.org/project/labinacan/) package, which it installs from PyPI. Its own code lives in `open_familyoffice/`.

## Units

The project studies four kinds of unit. Each one is a YAML file in `registry/`, and the site gives each kind an index page and each unit a page of its own:

- **Datasets** (`registry/datasets/`): the sources of data, such as prices, odds or economic series. A dataset's page lists the tickers that come from it and the strategies that read it.
- **Tickers** (`registry/tickers/`): the tradeable units, such as SPY or AAPL. A ticker's page links to its datasets, and lists the strategies and portfolios that use it.
- **Strategies** (`registry/strategies/`): the rules that turn data into actions on one or more tickers. A strategy's page lists the portfolios that hold it.
- **Portfolios** (`registry/portfolios/`): pools of strategies that work together for a better risk-return.

`registry/README.md` gives the fields of each kind. `open_familyoffice/units.py` reads and checks them, and works out the links back, so a file never lists the units that use it. `open_familyoffice/site/site.py` writes the pages, and `templates/` holds their templates and the top bar.

## The hourly tick

The project's one Modal app, `scripts/modal_app.py`, runs `open_familyoffice/tick.py` at minute 7 of each hour, UTC. Each tick does four things:

1. **Plan.** Each `prelive` or `live` strategy needs its tickers' series and its other series, at its horizon. A series that several strategies need is pulled at the finest of their horizons. A `retired` strategy needs nothing.
2. **Pull.** A series is due once in each period of its horizon: each hour, day, ISO week, month or quarter, in UTC (`open_familyoffice/schedule.py`). The fetchers are in `open_familyoffice/data/markets/fetchers.py`. A pull that fails is logged, and the tick goes on. A source that hangs or fails may take at most 15 minutes of a tick, and any source at most 45 (`open_familyoffice/storage/time_limit.py`).
3. **Strategies.** Each `live` strategy that is due records its target shares, with the latest prices, in its paper ledger. A prediction-market strategy records its orders instead, at the newest 00:00 UTC, or the newest hour for an hourly strategy. The tick replays the ledger's orders through the backtest's own contract replay. That replay fills each order at later trades, marks each position at its last trade and settles it at its payout. The tick records the paper account's new daily periods with the orders (`open_familyoffice/betting/contract_paper.py`).
4. **Portfolios.** Each `live` portfolio records its combined targets in its own ledger. A live portfolio holds only live strategies, which the registry's checks enforce. A paper portfolio can't hold a prediction-market strategy yet.

Two runs never work at the same time. A run that is due while another one works waits for it, up to 55 minutes (`open_familyoffice/storage/run_lock.py`).

No real money moves. What the tick records stays on the Modal Volume `open-familyoffice-data` (`open_familyoffice/store/store.py`):

- `observations/<dataset>/<symbol>.jsonl`: each value of a series, when the tick first saw it, and again each time the source revised it. So the record says when a value appeared or changed, also for a source that doesn't say so.
- `pulls.jsonl`: each pull, with its status and how many values were new or revised.
- `ledgers/strategies/<id>.jsonl` and `ledgers/portfolios/<id>.jsonl`: each paper-trading action. A line is `{"at", "targets", "prices"}`, or `{"at", "orders", "returns"}` for a prediction-market strategy.
- `state.json`: each series' last pull and each unit's last action.
- `state.jsonl`: the updates of `state.json` from a tick that still runs, or that was cut off. The end of the tick, or the next tick, folds them into `state.json`.

The deploy copies `evaluations/` and `ledgers/` from the Volume before it builds the site, and only reads them (`scripts/store_from_volume.py`). It also copies the daily series that the profiles of the tickers with a research report read (#2433). A daily run starts the deploy, so the site's paper parts are at most a day old. Each tearsheet says when its data were read.

A strategy's code is `open_familyoffice/strategies/<id>.py`, with each `-` of its id as `_`. It has one function, `targets(data, now)`, that returns the share of the strategy's capital in each of its tickers. `open_familyoffice/strategies/__init__.py` describes the rules.

The `modal` workflow deploys the app when `main` changes the package, the registry or the dependencies. It writes the data sources' keys into the Modal secret `open-familyoffice` from the repository's secrets, such as `FRED_API_KEY`, and EDGAR's contact, `SEC_USER_AGENT`. Squiggle's contact, for AFL fixtures, is `SQUIGGLE_USER_AGENT`. The narrative readings of new filings need `DEEPSEEK_API_KEY`. To run one tick by hand: `gh workflow run modal.yml -f run_now=true`.

## Develop

```bash
make install    # the locked dependencies, with the dev group
make lint       # the checks of code and prose
make lint BASE=origin/main  # the per-file checks read only the changed files
make test
make test BASE=origin/main  # only the tests that the branch's changes can affect
make build      # the site, in dist/
make serve
```

## First steps

`copier copy` set up this project from its answers, which `.copier-answers.yml` keeps. Its task drew the brand and, if you asked, set up the GitHub repository with `gh`. It printed what it couldn't do. Run it again at any time with `uv run python scripts/setup_repo.py`.

1. **Commit the lock.** The task wrote `uv.lock`. CI installs from it.
2. **Set the secrets** that the task listed, with `gh secret set <NAME>`.
3. **Write the project's part of each skill.** A skill that has a `project.md` beside its `SKILL.md` reads it first. The release's own steps, the breaking surfaces and the priorities of issues are examples.
4. **Remove the example's content:** the sample paper in `papers/`, the post in `posts/` and the review in `docs/literature/`. Write your own.

`scripts/check_leftovers.py` finds words of another project in the files. Put the words of the project that you came from in `scripts/leftover_terms.txt`.

## Take the template's changes

```bash
uvx copier update --trust
```

copier merges each later change of the template into this project, and keeps the project's own changes. It shows a conflict as one in Git. A new release of `labinacan` comes in the same way, as a new pin in `pyproject.toml`.

## The config

`[tool.labinacan]` in `pyproject.toml` holds the project's values:

| Key | What it is |
| --- | --- |
| `name` | the project's name as people read it |
| `package` | its Python package, which holds `__version__` and the brand |
| `env_prefix` | the prefix of its environment variables |
| `linear_team` | the Linear team that mirrors its issues |
| `maintainer` | the maintainer's GitHub login, whose issues agents may work |
| `hf_dataset` | the Hugging Face dataset of the inputs that its papers cite |
| `generated` | the files that a tool writes, which the checks of hand-written files skip |
| `data_only` | the folders whose changes alone run no lint and tests |
| `automatic_issue_workflows` | the workflows whose failure issues an agent may work |

`auto_merge_rule` is optional. It names a function, as `"path.py:function"`, that takes one file's name. A pull request from anyone that only adds files that the function accepts merges by itself once CI passes. With no rule, only the maintainer's and Dependabot's pull requests merge by themselves (`.github/workflows/auto-merge.yml`).

`main_runs` is optional. It lists the workflows that `auto-merge.yml` starts on `main` after its merge, because a merge with the workflow token starts no push run. Each one needs `workflow_dispatch`. With no list, they are `labinacan-ci.yml` and `deploy.yml`.

`roadmap_project` is optional. It is the number of the maintainer's GitHub project that is the Roadmap, which `scripts/linear_sync.py` keeps in step with Linear when `ROADMAP_TOKEN` is set. With no number, the sync skips the Roadmap. The token is a classic personal access token with the `project` scope. A private repository's token also needs the `repo` scope, or it can't see the issues to add them.

`[tool.labinacan.brand]` draws the mark, the logo and the social card, and gives the site's accent. After a change, draw them again with `uv run python scripts/brand_images.py`. `[tool.labinacan.size_budget]`, `[tool.labinacan.exchange]` and `[tool.labinacan.breaking]` are optional.

## Layout

| Path | What it holds |
| --- | --- |
| `open_familyoffice/` | the project's own code, and its brand |
| `labinacan.mk` | the Make targets that the `Makefile` includes |
| `scripts/` | the checks of code and prose, the changelog, mutation testing, the issue loop and Linear sync |
| `.claude/skills/` | the skills that agents follow |
| `.github/workflows/` | CI, the secret scan, the link check, auto-merge, the deploy, publishing and issue syncs |

The deploy (`.github/workflows/deploy.yml`) builds the site on each push to `main`. It syncs the site to Cloudflare R2 and posts new papers to X only when the repository variable `R2_BUCKET` is set. The project's own steps before the build go in a Make target that `DEPLOY_PREPARE` names.
| `papers/`, `posts/`, `docs/literature/` | the project's content |

## Licence

Copyright (C) 2026 Will Sackfield.

This program is free software. You can share it and change it under the GNU General Public License, which the Free Software Foundation publishes. Version 3 of the License applies, or, at your choice, any later version. See `LICENSE`.

The vendored skill in `.claude/skills/asd-ste100/` keeps its own MIT licence.
