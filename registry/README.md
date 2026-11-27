# The registry

The project's research units. Each unit is one YAML file, `registry/<kind>/<id>.yaml`, and the file's name is the unit's id. An id has letters, digits, `.`, `_` and `-`, and starts with a letter or a digit. `open_familyoffice/units.py` reads the files and checks them, and the site gives each unit a page. Do not write the links back, such as the tickers of a dataset. The loader works them out.

## Datasets

`registry/datasets/<id>.yaml` is a source of data, such as prices, odds or economic series.

| Field | What it is |
| --- | --- |
| `name` | the dataset's name as people read it |
| `description` | what it holds, and its limits, such as survivorship bias or revisions |
| `provider` | who publishes it |
| `url` | its home page |
| `access` | `free`, `key` (a free key) or `paid` |
| `frequencies` | the horizons of its data: `quarterly`, `monthly`, `weekly`, `daily` or `hourly` |

A dataset that needs a paid plan or a key that the project doesn't have yet is asked for in an issue first.

## Tickers

`registry/tickers/<id>.yaml` is a tradeable unit, such as a stock, a fund, a currency pair, a coin or the outcome of an event.

| Field | What it is |
| --- | --- |
| `name` | its name as people read it |
| `market` | `equities`, `bonds`, `fx`, `commodities`, `crypto`, `sports betting` or `prediction markets` |
| `venue` | the exchange, the bookmaker or the market where it trades |
| `currency` | the currency of its prices |
| `sources` | at least one `dataset` (an id) and the ticker's `symbol` in that dataset |

## Strategies

`registry/strategies/<id>.yaml` is a rule that turns data into actions on one or more tickers.

| Field | What it is |
| --- | --- |
| `name` | its name as people read it |
| `description` | what it does, in one paragraph |
| `horizon` | how often it acts: `quarterly`, `monthly`, `weekly`, `daily` or `hourly` |
| `status` | `prelive` (worked on), `live` (paper traded) or `retired` (stopped) |
| `tickers` | the ids of the tickers that it trades, at least one |
| `datasets` | optional: the series that it reads beyond its tickers' sources, each a `dataset` (an id) and its `symbol` there, such as FRED's `DGS10` |

A strategy's code is `open_familyoffice/strategies/<id>.py`, with each `-` of its id as `_`. The hourly tick pulls the data of a `prelive` or `live` strategy, and lets a `live` one act.

## Portfolios

`registry/portfolios/<id>.yaml` is a pool of strategies that work together for a better risk-return.

| Field | What it is |
| --- | --- |
| `name` | its name as people read it |
| `description` | what it combines, and why |
| `status` | `prelive`, `live` or `retired`, as for a strategy |
| `strategies` | at least one `strategy` (an id), each with an optional `weight` |

Give every strategy a weight, or none. Weights are positive and sum to 1.

A `live` portfolio holds only `live` strategies. So a strategy that a live portfolio holds can't be retired, or go back to prelive, until the portfolio retires or drops it. A `prelive` portfolio holds no `retired` strategy. A `retired` portfolio may hold any strategy.
