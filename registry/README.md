# The registry

The project's research units, and the baskets of tickers that they share. Each is one YAML file, `registry/<kind>/<id>.yaml`, and the file's name is the unit's id. An id has letters, digits, `.`, `_` and `-`, and starts with a letter or a digit. `open_familyoffice/units.py` reads the files and checks them, and the site gives each unit a page. Do not write the links back, such as the tickers of a dataset. The loader works them out.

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
| `publish` | what the public site may show from it: `raw` (its values, because its terms allow it), `derived` (only results computed from it, such as metrics, verdicts and a strategy's returns) or `none` (nothing yet, while its terms are unread or need a contract). Yahoo's values stay private on the Modal Volume (#340). |
| `survivorship` | `free` (it keeps delisted and expired assets), `biased` (it drops them) or `unknown` (the provider doesn't say). A backtest on a `biased` dataset overstates returns ([crypto-survivorship-bias](../docs/literature/crypto-survivorship-bias.md)). This matters only to a strategy that chooses from a universe that changes over time, so the harness warns only then (#1058). A list of single stocks (#3682), or of coins other than bitcoin and ether (#3684), gets its own warning, whatever the dataset: see *Universes*. |

A dataset that needs a paid plan or a key that the project doesn't have yet is asked for in an issue first.

Futures and futures options have no adequate free source (#221). Yahoo Finance's `=F` series are front months with an unstated roll and no expired contracts, so they are a fallback only. The harness back-adjusts them at the roll days that each future's `last_trading_day` states (#2836). Databento's free credit is a trial, not a source. Norgate Futures and Databento CME Globex are the paid choices. Options have a free source, optionsDX, for a few underlyings. `cboe-indices` gives the daily values of eight fixed option rules, such as a monthly covered call (#3925).

## Tickers

`registry/tickers/<id>.yaml` is a unit with a price or a value, such as a stock, a fund, a currency pair, a coin, the outcome of an event, or an economic series that no one can trade.

| Field | What it is |
| --- | --- |
| `name` | its name as people read it |
| `market` | `equities`, `bonds`, `fx`, `commodities`, `real estate`, `crypto`, `sports betting`, `prediction markets`, `futures`, `options`, `futures options`, `art`, `nft`, `memecoins` or `economic`. `real estate` is the funds that hold listed property firms (REITs), such as VNQ, and the prices of homes (#1714). `art` is the shares in one painting (`MW-013` is the painting of Masterworks 013, LLC, #1710). `economic` is a series that describes the economy, such as CPI or GDP. `nft` is a collection of tokens on Ethereum (#1711). `memecoins` is a launchpad of tokens, such as pump.fun (#1713). `art`, `nft`, `memecoins` and `economic` need `tradable: false` |
| `tradable` | optional, `true` by default. `false` for a series that no one can buy, such as an index or a FRED series. No strategy may hold an untradable ticker, and the graphs read them (#560) |
| `venue` | the exchange, the bookmaker or the market where it trades. For an untradable ticker, its publisher. The site shows it as a tag, so it has at most 40 characters (`fields.MAX_TAG`, #3120). Put details, such as when a bar closes, in the dataset's `description` |
| `regulated` | `true` if a market regulator or a licence oversees the venue, else `false`. An untradable ticker has `false`. About 70% of unregulated crypto exchanges' 2019 volume was wash trading ([crypto-wash-trading](../docs/literature/crypto-wash-trading.md)). So a tradable ticker in `crypto` must have `true`, and the registry refuses it otherwise: take a coin's prices from `coinbase-exchange`, or set `tradable: false` for a coin that is only a signal (#1701). |
| `currency` | the currency of its prices. For an untradable ticker, the currency area that it describes |
| `sources` | at least one `dataset` (an id) and the ticker's `symbol` in that dataset |
| `hourly` | optional: a `dataset` and a `symbol` that give the ticker's hourly bars in place of its first source, for a longer history (#1360). Only an hourly strategy reads it. A daily strategy reads the first source still. The dataset must list `hourly` in its `frequencies`. The US ETFs that hourly strategies hold read `alpha-vantage-intraday`, back to 2000. The seven major currency pairs that Dukascopy quotes, EURUSD, GBPUSD, AUDUSD, NZDUSD, USDJPY, USDCHF and USDCAD, read `dukascopy`, back to 2003 (#3287). Its bars are a bank's mid quotes, not interbank prices. BTC-USD and ETH-USD need no `hourly`: their first source, `coinbase-exchange`, gives hourly bars back to 2015 (#1701). Yahoo keeps only about 730 days of hourly bars. An hourly strategy's record hashes its tickers' hourly sources, so a changed source needs a new backtest |
| `contract` | a future's, and only a future's: its `multiplier` (the currency one point of the price is worth), its expiry `months` as month codes (`F` for January to `Z` for December, such as `[H, M, U, Z]`), its `roll`, the rule that moves the series to the next contract, in words, its `trigger` and its `adjustment`. A provider's series, such as Yahoo's `=F` series (`trigger: provider`), with `adjustment: ratio` also needs a `last_trading_day`: its `month` (0 for the contract month, -1 for the month before), `from` (`start`, `end`, a day of the month, or a weekday such as `third friday`) and `bars`. With `start`, `bars` is the day's place among the month's bars, from 1. Otherwise it is how many bars the day comes before the month's last bar, or before its last bar on or before the day. The harness back-adjusts the series by ratio on the first bar after that day (`open_familyoffice/storage/futures_rolls.py`, #2836). A daily series can roll up to 2 sessions from there, at a jump above 5% that is far larger than the stated bar's gap (#4029). The optional `moves: false` keeps every roll on its stated bar, as for `CL` |
| `chain` | an option's or a futures option's, and only theirs: the `underlying` ticker, the `style` (`american` or `european`) and the `multiplier` (the units of the underlying in one contract) |
| `replication` | an index of a rule that trades options, and only its, in place of a `chain` (#3925): `roll_bps`, the cost of one monthly roll of its options in basis points of the position's value, the `https://` `source` that states how the index prices them, and the day it was `checked`. No one can buy the index, so the ticker stands for the rule, copied with listed options, and it may be tradable. The index prices new options at the mid quote or at a traded average, so it leaves out the half-spread and the commission. The harness charges `roll_bps` at each third Friday that a position is held (`open_familyoffice/fees/rolls.py`), and the `spread` at each entry and exit. The `CBOE-` tickers' costs come from SPY's option chains at 228 monthly rolls (`scripts/option_index_costs.py`) |
| `spread` | optional, for a liquid asset: its quoted bid/ask spread, which the harness uses in place of its estimate from daily ranges (#841). `bps` is the spread in basis points, `since` the first day it holds, `source` the `https://` page that states it, and `checked` the day the page was read. Before `since`, such as before decimalisation in 2001, the estimate stays. SPY, IWM and TLT have 1 bp and EEM 2 bp, from each issuer's 30-day median bid/ask spread on 2026-11-29. SPY's page shows 0.00%, and 1 bp is one cent at 100 dollars, so 1 bp covers its prices since 2001. A tradable `fx` pair can have one too (#1175). From 2024-01-01, the start of Yahoo's hourly bars, GLD and HYG have 1 bp and SLV and SPYD 2 bp, from each issuer's 30-day median read on 2026-12-01. EURUSD and USDJPY have 1 bp: tastyfx states a minimum spread of 0.8 pips on each. That is under 0.8 bp of EURUSD above 1.01, and under 0.6 bp of USDJPY above 139, their lows since 2024. It is a dealer's minimum, so a typical fill can cost more. Every tradable pair's spread holds from 2010-09-01 (#1358). Yahoo's daily bars of a pair have no high or low after 2010-08-03 (#933), so there is no estimate from then on, and a later `since` leaves the months before it with no spread at all. From 2010-09 to 2023-12, `bps` was at or above Dukascopy's quoted spread at 23:00 UTC, next to the daily close, on 62% (GBPUSD) to 97% (EURUSD) of the days. In 2010 to 2012 it was up to 0.7 bp below the year's median. MGC (micro gold futures) has 1 bp from 2024-01-01. No page states its spread, and CME's site refuses automated reads, so 1 bp is a bound read from the tick: USD 0.10 an ounce, and gold stayed above USD 2,400 in Yahoo's hourly bars, so 1 bp is more than two ticks. From 2024-01-01, DBA has 4 bp, DBB 5 bp and DBE 24 bp, from Invesco's 30-day median on 2026-12-24 (#4485). The SEC's file of 2013 spreads gives them 3.9, 9.1 and 9.0 bp. USO has a stand-in of 9.13 bp from the same date, because no readable page states its spread and the SEC's file has no row for it. It is the stand-in of the S&P 100's stocks (*Universes*, below), and probably too high. From 2004-09-23, its inception, VNQ has 1 bp from Vanguard's 30-day median on 2026-12-30 (#4951). No page that could be read states a spread for QQQ or SMH, so they keep the estimate. That estimate is mostly the bar's volatility, not its spread (`open_familyoffice/costs/spreads.py`). The S&P 100's stocks have one from 2013-01-01 (*Universes*, below, #2302). On `dukascopy`'s hourly bars, a fill pays the wider of the bar's own `Spread` and `bps`, at every date (#3296). The bank's quote is only a lower bound for a retail client, so `bps` is the least that a fill pays, before `since` too. A fill at a time with no such bar keeps the rule above |
| `borrow` | optional: the yearly fee to borrow the ticker's shares for a short, in place of the venue's default (#4585). `percent` is the fee in percent of the position's value a year, `source` the `https://` or `ftp://` address that states it, and `checked` the day it was read. The fee of that day stands in for every day of a run. A record warns while a ticker of a short book has no fee of its own |
| `rates` | a tradable `fx` ticker's, and only its: the `base` and `quote` ticker ids of its two currencies' short-rate series, such as `USDJPY`'s `IR3TIB01USM156N` and `IR3TIB01JPM156N` (#1081). A held pair earns the base rate less the quote rate each day, and a short pays it (`open_familyoffice/costs/fxcarry.py`). The harness reads each rate as it was known at the time, from FRED's vintages. ALFRED's first vintage of these rates is 2013-06-04, so a value from before then counts from its estimated first release, as on the bars (#1102, #1130). A period with a rate not known yet earns no carry, and a check warns. A pair posts no capital, so the book's cash still earns the bill rate on its notional |
| `real_exchange_rate` | optional, and only for a tradable `fx` ticker: the id of the ticker whose series is the real effective exchange rate of the pair's base currency, such as `JPYUSD`'s `RBJPBIS` (#5079). The seven pairs quoted in US dollars name the BIS broad index from FRED. A rule reads it with `real_exchange_rate` |
| `value_field` | optional, for an untradable ticker whose series has several fields and no `value`: the field of its first source that its research profile reads (`scripts/ticker_profile.py`, `open_familyoffice/research/profile.py`), as lower-case letters, digits and underscores. Each CFTC position ticker names its report's speculators' net position: `noncomm_net` for `legacy`, `mm_net` (managed money) for `disagg` and `lev_net` (leveraged money) for `tff` (`open_familyoffice/data/macro/cot.py`). `COT-RELEASE` names none. With no field, the profile reads `value` |
| `fees` | optional: the venue whose fees every fill of the ticker pays, whatever the run's venue, as a key of `costs.VENUES` (#1347). A run's default venue charges a stock fee a share, and a spot crypto pair's "share" is one coin. So `BTC-USD` and `ETH-USD` name `coinbase-advanced-us`. `BITO`, an ETF, names none and pays the run's stock fee. A currency pair pays `ibkr-fx` by its own rule (#1189). An A share has no `fees`: it always pays `ibkr-stock-connect` (#1547). A UK REIT has none either: it pays `ibkr-lse` (#4569) |
| `a_share` | optional: the board of a stock listed in Shanghai, `main` or `star` (#1547). It sets the stock's daily price limit, 10% or 20%, and its venue's fees. See *Shanghai A shares* below |
| `uk_reit` | optional: `true` for a UK real estate investment trust that is listed in London (#4569). Its fills pay the stamp duty, and its payouts are taxed as property income. See *London property shares* below |
| `events` | optional: the ticker of the scheduled events, such as a release or an FOMC statement, at which a taker's contract order is cancelled (#2852). A prediction-market series names it. A fill at a trade at or after the first event after the decision is not allowed. An event bar whose `scheduled` value is 0 does not count. `KALSHI-CPI` names `CPI-RELEASE` |
| `team` | optional: the national football team of the ticker's country, as `international-results` names it, such as `South Korea` (#1912). The `cup` input reads its matches |
| `share_count` | optional: the classes of common stock that the ticker's `sec-xbrl` `shares_outstanding` counts (#2723). SEC's `companyfacts` omits a count that a cover page gives by class, so the series stops or never starts. `ALL` adds every class: use it only when the classes have equal claims on earnings and assets. `COMMON` counts the stock tagged `CommonStockMember`, for a cover that also lists units. A class's code, such as `A`, counts that class only, for a company whose other class has a vote and no claim. The other fields don't change, unlike with `share_class` |
| `share_class` | optional: the traded class, such as `A`, of a company that tags its earnings per share and its share counts by class (#4565). `sec-xbrl` then reads that class for `eps_diluted`, `eps_diluted_q`, `shares_diluted` and `shares_outstanding` |
| `dividend_source` | optional: the country that the ticker's dividends come from, as an ISO 3166 code, such as `CH` (#2475). It sets the tax withheld on them, at the rate that each regime's resident bears after treaty relief (`withholding.WITHHOLDING`). With no field, a USD-quoted ticker is `US`, a CNY-quoted ticker is `CN`, and any other ticker's dividends stay gross. Set it on a foreign company quoted in USD, such as an ADR or a foreign private issuer. `SPINCO-2078008` (Versigent) is Swiss-resident, so it names `CH`. A country with no rates in `withholding.WITHHOLDING` fails the backtest |
| `aliases` | optional: the other names that news gives the company, each in lower case, such as Alphabet's `google` (#963). GDELT's news counts match an article to the ticker by its cleaned name or by one of these |
| `title_names` | optional: allowlisted lower-case names that GDELT also matches as whole words in an article's cleaned `<PAGE_TITLE>`, for one-word brands that GDELT's organisation extractor misses (#3447). Add a name only after a labelled sample shows precision of at least 0.9 (`docs/analyses/gdelt-title-match.md`) |
| `exact_aliases` | optional: organisation names as GDELT writes them, each in lower case with its legal suffix, such as Bank of America's `america corp`. GDELT's news counts match one before the suffix is dropped (#4316). Use it only where the suffix tells two companies apart, and add a name only with a labelled precision of at least 0.9 (`docs/analyses/gdelt-company-names.md`) |

**Paintings (#1710).** Each painting that Masterworks has offered on SEC EDGAR is a ticker, `MW-<number>`, with one source for each issuer that it has had, oldest first. The tick pulls the last one. `scripts/masterworks_tickers.py --write` adds the paintings that were offered since. A number that two Vaults used for two paintings gives two tickers, such as `MW-326-V2`. No strategy can hold a painting. An offering is open for a few weeks, and only the sale of the painting returns the money. From 2026-10-19 the secondary market is a bulletin board that matches no orders, and Masterworks says that it may be closed to some holders outside the US. `open_familyoffice/art/replay.py` replays a rule over the offerings, and [the study](../docs/analyses/masterworks.md) buys every one.

**NFT collections (#1711).** Each ticker is one ERC-721 contract on Ethereum, `NFT-<symbol>`. The set is the 20 contracts of each year since 2021 with the most ETH volume that the wash-trade rules don't flag. So a collection that died later stays in. `scripts/nft_collections.py` pulls the history, measures the wash trades and writes the tickers. A year's list is known only at the end of that year, so a study that starts earlier must not use it to choose. No strategy can hold a collection, because no regulator oversees the marketplaces (the rule of #1701). [The analysis](../docs/analyses/nft-collections.md) gives the wash share and what became of each year's top collections.

**Memecoins (#1713).** `PUMPFUN` is pump.fun, a launchpad on Solana, with one bar for each day: its launches, its graduations and its volume. A token has no ticker, because tens of thousands are launched each day and most die within the hour. They have one row each in `memecoins/pumpfun/tokens.parquet` on the Modal Volume, with the dead ones. `scripts/pumpfun_pull.py` pulls them from a public archive and checks the launches against the chain. `scripts/pumpfun_tokens.py` writes the rows, and `scripts/pumpfun_study.py` makes [the study](../docs/analyses/pumpfun.md). No strategy can hold a memecoin: pump.fun isn't regulated, and it has been closed to UK users since December 2024. The archive ended in October 2026, so the tick doesn't pull it.

**Homes (#1714).** `UK-HOMES` is a monthly index of the prices of homes in England and Wales, with a field for each region and type. This repository fits it to the homes that sold more than once in HM Land Registry's data (`open_familyoffice/property/repeat_sales.py`). `UK-RENTS` has the ONS's average rents, and `UK-MORTGAGE-2Y` the Bank of England's quoted mortgage rate. No strategy can hold a home, so `UK-HOMES` has `tradable: false`. Use a listed property fund for a rule that trades. `scripts/property_pull.py` pulled the first history on this machine. Once a day after the tick, `open_familyoffice/property/releases.py` looks for a new release, keeps it on the Modal Volume and adds its month (#4570). `open_familyoffice/property/replay.py` buys, lets and sells a home with the costs and taxes of each date, and [the study](../docs/analyses/property.md) compares it with shares, gilts and cash.

**Which market a ticker is in.** A listed future is in `futures`, whatever its underlying: an index, a rate, a currency or a commodity. An option on a future is in `futures options`. An option on any other ticker is in `options`. An index of a rule that trades options, such as Cboe's BXM, is in `options` too (`replication`). So a ticker is in one market.

**Futures and options are series, not contracts.** A future's ticker is its continuous series, made by the stated roll. An option's ticker is the chain on its underlying, except an index with a `replication`. A strategy picks contracts from it by a rule, such as the 30-delta put nearest to 30 days to expiry. `units.load` checks that the chain's underlying exists, and that a futures option's underlying is a future.

## Universes

**The S&P 100, as of 2026-11-29 (#830).** The maintainer chose the S&P 100 as the universe of US stocks for #425's stock strategies (#828, #829). Its 101 members (Alphabet has two share classes) come from the index's list on Wikipedia, dated 21 September 2026, read on 2026-11-29. Each one's CIK and exchange come from Wikipedia's list of S&P 500 companies, because SEC EDGAR refuses a client with no contact. Each is a ticker with a `yahoo-finance` and a `sec-edgar` source. `BRK.B` is `BRK-B`, as Yahoo writes it.

**It is survivor-biased.** Every member is alive, large and in the index today. A backtest on it sees no stock that failed, shrank or left the index before 2026, so its returns are too high. The harness adds the survivorship warning for Yahoo's data (#231). A universe with no look-ahead needs past index members or delisted stocks, which #663 looks for.

**Its quoted spreads (#2302).** The SEC publishes [each US stock's spreads for each trading day of 2013](https://www.sec.gov/data-research/sec-markets-data/spreads-depth-individual-security). A stock's `spread` is the median of its daily time-weighted relative quoted spreads in that file, from 2013-01-01 on (`scripts/sp100_spreads.py`). The median of the 137 stocks with a row is 2.5 bp, where the estimate from daily ranges charged about 65 bp in #2092's replays. The file gives SPY 0.6 bp, and IWM and TLT 1.0 bp, close to their issuers' figures in 2026. In the week of 7 December 2015, the mean quoted spread of S&P 500 stocks was 3.55 bp ([Hagströmer 2019](https://www.hec.edu/sites/default/files/documents/overestEspr-v12.pdf), Table 1).

- **Companies are matched by hand.** `META` reads the row of FB, and `LIN` that of Praxair. In 2013, the symbols DD, DELL, DOW and SNDK belonged to other companies.
- **A stock with no row of its own has a stand-in.** 18 tickers, such as `AVGO`, `PLTR` and `DELL`, have 9.13 bp. That is the 95th percentile of the quoted spreads in Hagströmer's Table 1, so it is probably too high for most of them.
- **Before 2013, the estimate stays.** It is probably too high there too.
- **One value holds for every month.** So it is too low in a crisis such as March 2020. It is also too low for a stock whose price fell far after 2013, because the tick of one cent is then a larger share of the price. It is too high for a stock whose price rose far, such as `AMD`, at about USD 4 in 2013. [The study of spreads](../docs/analyses/spread-breakeven.md) (#2363) finds how much wider every quote must be before a verdict changes. Six of the eight passing strategies still pass at 32 times, `sp100-attention` at 5.5 times and `pead-sp100-sue` at 4.5 times. No rejected one passes with no spread at all. A spread measured for each month waits for a dataset of quotes (#2403).

**The new listings' spreads (#4865).** Most stocks of the `new-listings` basket listed after 2013, so the SEC's file has no row for them. `scripts/listing_spreads.py` fits theirs to the 961 stocks of that file that traded over USD 100,000 a day. The fit uses each stock's dollar volume, volatility and price, and explains 88% of the variance of the logs. Each stock's values come from the sessions before day 100 from its listing, so no later price changes them. The median is 19 bp. Eight stocks that `rights-offering-companies-short` trades too keep the estimate, because a new cost would put its published record out of date. One value holds for every month, as above.

**Its departed members (#890, #1352).** The members that left the index since 2008 and still trade read Yahoo (#890). Sixteen that were delisted, or whose symbol passed to another company, read, as 17 tickers, `alpha-vantage-prices` (#1352): AGN, AVP, BHI, CELG, COV, `DD.OLD` (E. I. du Pont to 2017-08-31), DWDP, DD (DuPont de Nemours from 2019-06-03), HNZ, HSH (to 2012-06-27, before a bad bar), MER, RTN, TWX, WAG, WBA, `AA.OLD` (Alcoa, now Howmet, under HWM) and DOW (Dow Inc.). Each one's CIK was checked on SEC EDGAR. Sixteen are still missing. Ten symbols passed to another company, and Alpha Vantage has only the later one: APC, EMC, MON, S, WB, EP, SGP, FOX, FOXA and NWSA. Five have no series: BNI, CBS, NYX, TYC and WYE. AABA's membership is one revision of the article in 2020, after Altaba was delisted.

**When the harness warns (#1058).** A strategy chooses from a universe that changes over time when its rule reads `member` (an index's members as known then) or `since(distribution)` (a cohort of spin-offs). Such a strategy gets the survivorship warning when one of its tickers reads a `biased` dataset (`open_familyoffice/evaluation/survivorship.py`). A strategy that names a fixed set of funds, such as `SPY`, or a basket of ETFs, futures or currency pairs, passes the check: no asset leaves its universe, so the delisted assets that the data drop aren't assets it could hold. For a `member` rule, the warning also counts the index's members with a price here, at the time of the run when they are fewest, from the index's first known members table on. The index has about `membership.COMPANIES` members, so the rest are missing, such as delisted members. #1352 adds Alpha Vantage's delisted prices for these strategies.

**A list of single stocks gets the warning too (#3682).** The list was chosen when the strategy was written, after the backtest's start. So it can favour stocks that did well since. The harness warns when a strategy names at least one single stock and its rule reads neither `member` nor `since(distribution)`. It warns even when the dataset keeps delisted stocks, because the problem is the choice and not the data. A single stock is a ticker with a `sec-xbrl` source, which holds the accounts that a company files. To clear the warning, take the stocks from an index basket and read `member` in the rule.

**A list of coins gets the warning too, unless it names only bitcoin and ether (#3684).** The harness warns when a strategy names a coin other than `BTC-USD` and `ETH-USD` (`survivorship.LARGEST`) and its rule reads neither `member` nor `since(distribution)`. A coin is a ticker with a `coinbase-exchange` source, so the fund `BITO` isn't one. Coinbase's data keep delisted coins, but that doesn't show that the list was chosen without hindsight.

The rule comes from a ranking of Coinbase's 480 USD products on 2026-12-20, delisted ones too, without stablecoins and wrapped or staked coins. It ranks them by dollar volume over the 90 days before each date. A list of *n* coins passes when its coins are the *n* largest, each time that one of them first has 90 days of bars:

| List | Result |
| --- | --- |
| bitcoin | passes: the only coin in October 2015, and the largest at the start of 126 of 135 months |
| bitcoin and ether | passes: the two largest in August 2016, and at the start of 118 of 124 months since |
| bitcoin and BCH | fails: BCH was 4th of 4 |
| bitcoin and XTZ | fails: XTZ was 11th of 14 |
| XLM and XRP | fails: they were 7th and 5th of 10 |
| FIL | fails: it was 23rd of 36 |
| EOS, FIL, XRP and XTZ | fails: none was in the top four |
| `crypto-coinbase`, 14 coins | fails from June 2019, when XLM joined. Only 4 of the 14 were among the 14 largest in January 2022 |

- **The pair isn't always the two largest.** Litecoin or XRP passed ether in six months, such as January 2018 and February to May 2025.
- **Coinbase's own choice stays.** The ranking covers only the coins that Coinbase chose to list, and it listed four or fewer until August 2018.
- **A strategy that holds bitcoin among funds passes.** The ranking says nothing on whether bitcoin belonged in such a list before it traded.

```text
AAPL ABBV ABT ACN ADBE AMAT AMD AMGN AMT AMZN ANET AVGO AXP BA BAC BKNG BLK BMY BNY BRK-B C CAT
CMCSA COF COP COST CRM CSCO CVS CVX DE DELL DHR DIS DUK EMR FDX GD GE GEV GILD GM GOOG GOOGL GS
HD IBM INTC INTU ISRG JNJ JPM KO LIN LLY LMT LOW LRCX MA MCD MDLZ MDT META MMM MO MRK MS MSFT MU
NEE NFLX NOW NVDA ORCL PANW PEP PFE PG PLTR PM QCOM RTX SBUX SCHW SNDK SO T TMO TMUS TSLA TXN
UBER UNH UNP UPS USB V VZ WFC WMT XOM
```

**The members that left (#890).** The index's history (`index-history`, #865) names 74 symbols that were members from December 2008 and aren't now. Each was matched to a CIK in SEC EDGAR, and the company name its row gave was checked against EDGAR's. The 39 below still trade, as the same company, and are registered with Yahoo prices, their CIK and their index symbol. Colgate-Palmolive is `CL.N`, because `CL` is crude oil. Apache, Cigna and Xerox now file under a new holding company's CIK, so their XBRL history starts then.

```text
AEP AES AIG ALL APA BAX BIIB CHTR CI CL.N CPB CTSH DVN EBAY ETR EXC F FCX HAL HIG HON HPQ IP KHC
KMI MET NKE NOV NSC OXY PYPL RF SLB SPG TGT TJX WMB WY XRX
```

Four were renames that keep their CIK, so `membership.ALIASES` maps them: Kraft Foods to Mondelez, United Technologies to RTX and Sara Lee to Hillshire. The page's "CTS" row names Cognizant, whose symbol is CTSH. Not registered yet:

- **Symbols that now name another company:** AA (Alcoa Inc, now Howmet), DD (E.I. du Pont until 2017), DOW (Dow Chemical until 2017), FOX, FOXA and NWSA (the old News Corp and 21st Century Fox), S (Sprint, now SentinelOne), WB (Wachovia, now Weibo), EP (El Paso), SGP (Schering-Plough), APC (Anadarko) and TYC (Tyco, now Johnson Controls). Their membership series mixes companies, so they need a date-aware mapping.
- **Delisted, with no free prices:** Altaba, Allergan, Avon, Baker Hughes Inc, Burlington Northern, CBS, Celgene, Covidien, EMC, Heinz, Hillshire, Merrill Lynch, Monsanto, NYSE Euronext, Raytheon Co, Time Warner, Walgreens (WAG and WBA), Wyeth and DowDuPont. They can't be held, so they wait for a source with delisted prices (#663).

The universe stays survivor-biased until those are in: the stocks that failed or were taken over are the ones missing.

**Spun-off companies (`spinco-prices`, #829, #889).** Each kept spinco in `sec-edgar/spin-offs` has a ticker `SPINCO-<CIK>` sourced from `spinco-prices/<CIK>`, so a reused symbol can't mix two companies. The initial pull kept 70 survivors of 779 spincos from Yahoo. Alpha Vantage then filled 21 that Yahoo drops, delisted ones or ones whose symbol Yahoo gives to a later company, as `SPINCO-<CIK>` from `spinco-prices-av/<CIK>` (#970). The pull of 2026-12-02 counted 560 with no distribution date, 110 with no XBRL ticker, 5 with no prices from either source and 13 mismatched.

**Shanghai A shares (#1547).** Seven stocks of the Shanghai Stock Exchange's main board are tradable: `600519.SS`, `601398.SS`, `600036.SS`, `601318.SS`, `600900.SS`, `601857.SS` and `600030.SS`. They are large companies of today, so the set is survivor-biased. A foreign investor buys them in Hong Kong's Stock Connect, through Interactive Brokers.

- **Who can buy.** An individual can buy an eligible main-board stock, in the UK too. Only an institutional professional investor can buy a STAR Market stock ([the exchange's page](https://english.sse.com.cn/access/stockconnect/eligibility/)). So `688981.SS` (SMIC) has `tradable: false`. All eight are in HKEX's list of eligible stocks of 24 December 2026. Stock Connect opened on 17 November 2014, and a run that starts before it gets a warning.
- **The index.** `000001.SS` is the SSE Composite, which nobody can buy. `ASHR` and `CNYA` are US funds of A shares, in dollars. Yahoo gives only one bar of the CSI 300 index, so `ASHR` stands in for it.
- **The currency.** The prices and the dividends are in yuan. The harness multiplies each by the last rate of FRED's `DEXCHUS` that was known then, so a run is in US dollars (`open_familyoffice/costs/currency.py`). `scripts/backtest.py <strategy> --currency CNY` prints the same run in yuan, and writes no record.
- **The price limit.** A stock can't close further than 10% from its last close, or 20% on the STAR Market. A close at the upper limit stops a purchase, and one at the lower limit stops a sale. The order waits for the next bar. A bar with no volume is a suspension, and stops both.
- **T+1.** A share bought today can't be sold today. A daily strategy fills once a day, so it can't break the rule. An hourly strategy could, so the registry refuses an A share in one. The harness stops a run that holds one short.
- **The costs.** The commission is 0.08%, at least CNH 15. The exchange's fees are 0.00641% a side. The stamp duty changes with the date, and is 0.05% of a sale since 28 August 2023 (`open_familyoffice/fees/duty.py`). The transfer fee of Hong Kong's clearing house is left out, because no page that states it was found.
- **A bar is known late.** Shanghai closes at 07:00 UTC, but a bar counts as known at 16:00 UTC. So a signal is never early.
- **Some bars are false.** Yahoo's bar of `600519.SS` for 29 October 2018 repeats the close before it, with no volume. The harness reads it as a suspension, and the next bar holds both days' moves.

**London property shares (#4569).** `IUKP.L` is an Irish fund of UK property companies. `LAND.L`, `BLND.L`, `SGRO.L` and `BBOX.L` are UK REITs. The four companies are large today, so the set is survivor-biased.

- **The currency.** Yahoo quotes them in pence, so their `currency` is `GBX`. The harness converts each price and payout at FRED's `DEXUSUK` (`open_familyoffice/costs/currency.py`). `scripts/backtest.py <strategy> --currency GBP` prints the same run in pounds, and writes no record.
- **The costs.** The commission is 0.05%, at least GBP 3. A buyer of a REIT also pays a stamp duty of 0.5%. A buyer of `IUKP.L` pays none, because it is a foreign fund with no UK register.
- **The tax.** A REIT's payout is property income, and not a dividend. A UK holder pays the income rate on it, less the 20% that the REIT withheld. A holder in the US, Australia, New Zealand or the UAE bears 15%. The distributions of `IUKP.L` are taxed as dividends, and nothing is withheld. The fund holds REITs, which withhold tax before the money reaches it.
- **The history.** Yahoo has some prices from years before its dividends, so the reads leave those years out (`open_familyoffice/storage/false_bars.py`). `IUKP.L` starts in January 2013, and `LAND.L`, `BLND.L` and `SGRO.L` in January 1993. `BBOX.L` starts at its listing in December 2013.
- **Who can hold one.** A daily or an hourly strategy can, but a live one can't, because the paper ledger doesn't convert currencies.

**London bond funds (#4599).** `SLXX.L` (sterling investment-grade corporate bonds, in GBP) and `IHYG.L` (euro high-yield corporate bonds, in EUR) are Irish UCITS ETFs listed in London. Yahoo quotes both in full units (pounds and euros, not pence). Both are HMRC reporting funds since 2010 (`open_familyoffice/offshore_funds/__init__.py`), pay `ibkr-lse-funds` with no stamp duty, and convert via FRED's `DEXUSUK` and `DEXUSEU`. Their reads start on 2013-01-01 because Yahoo has no distributions before February 2013 (`open_familyoffice/storage/false_bars.py`).

## Baskets

`registry/baskets/<id>.yaml` is a named group of tickers that strategies share, such as the S&P 100 (#3327). A strategy says `basket: sp100` in place of a list of tickers. `open_familyoffice/baskets/__init__.py` reads the files.

| Field | What it is |
| --- | --- |
| `name` | its name as people read it |
| `description` | what it holds, and its limits, such as survivorship bias |
| `kind` | `index`, `sector`, `theme` or `set`. A `set` is a fixed list, such as the football divisions |
| `members` | the ids of its tickers, at least one |
| `index` | an `index` basket's, and only its: the index whose history the rule's `member` input reads, such as `sp100` |
| `source`, `formed` | a `sector`'s or a `theme`'s, and only theirs: the `https://` page that states the members, and the date they were chosen |
| `proxy` | optional: the tradable ticker of a fund that tracks the basket |

- **The order of the members counts.** A strategy's fingerprint hashes its tickers in order. So a list moved to a basket in the same order keeps its backtest. An edit to a basket's members makes the backtest of each of its strategies stale.
- **Don't write out a list that a basket holds.** A test fails when a strategy's `tickers` are a basket's members in the same order.
- **An index basket isn't point in time by itself.** It lists each ticker that was a member at any time. The rule's `member` input says who could be held on each date.
- **No strategy can be on a sector or a theme yet.** Its members were chosen on the `formed` date, so a backtest from before it looks ahead. The harness can't start a backtest at that date yet, and the loader refuses the strategy.

## Strategies

`registry/strategies/<id>.yaml` is a rule that turns data into actions on one or more tickers.

| Field | What it is |
| --- | --- |
| `name` | its name as people read it |
| `description` | what it does, in one paragraph |
| `horizon` | how often it acts: `quarterly`, `monthly`, `weekly`, `daily` or `hourly` |
| `status` | `prelive` (worked on), `live` (paper traded) or `retired` (stopped) |
| `tickers` | the ids of the tickers that it trades, at least one. A strategy gives `tickers` or `basket`, not both |
| `basket` | the id of a basket, or a list of them, in place of `tickers` (#3327): see *Baskets*. The strategy trades every member, each once, in the basket's order |
| `reads` | optional: registered ticker ids that a rule's `ticker()` input may read without trading (#1411). The harness and the tick pull their prices, and they are never scored, held, costed or put in the benchmark. The only check that names them is `data quality`, a warning. It reports each one's bars, and any gap of more than 31 days, in which the rule reads the ticker as ended (#2219). They may be untradable, and may not repeat an id in `tickers` |
| `datasets` | optional: the series that it reads beyond its tickers' sources, each a `dataset` (an id) and its `symbol` there, such as FRED's `DGS10` |
| `parameters` | optional: each parameter's name and its one value, a string, a number or `true`/`false`, such as `lookback: 20`. The trial ledger (#7) and the sensitivity tests (#11) name them |
| `rule` | what it does, in the grammar below (#612). A strategy with no rule needs code of its own, which is the exception below |
| `edges` | optional: the dependency-graph edges that it rests on (#430), each a `graph` (`all`, the graph over every ticker, or `macro` for its first builds), a `source` and a `target` series, and maybe a `method`. The verdict reports each one's kind and whether it is still usable, as a warning that doesn't change the verdict |
| `search` | optional: the grid of a strategy that searches its own parameters, such as `lookback: [20, 60, 120]` (#435). Each name is one of its `parameters`, with 2 or more values of its type. The harness runs each point as a trial, and deflates the Sharpe ratio for all of them. A strategy that tunes itself must declare its grid: the harness can't see a search inside its code. Code binds a point through a `with_parameters(parameters)` function in its module |
| `benchmark` | optional: the strategy's named benchmark (#961), either `cash` (the bill rate) or a tradable ticker id in the registry. When omitted, the benchmark is buy-and-hold of the strategy's universe (plus 1/N for two or more tickers). Buy and hold starts with equal shares of the tickers listed then. When a later ticker lists, it shares the book equally again (#1422). The harness also reports excess over the market's main competitor (`SPY`, `BTC-USD`, `GLD`, `AGG` or `cash`) as a non-gating warning |
| `leverage` | optional: the strategy's gross exposure cap Σ\|w\| (#962), from 1 to 10 (by default 1). A rule's `gross` may not exceed `leverage`. Borrowed cash pays the bill rate plus the venue's margin spread |
| `fill` | optional: the price of the day's bar that an order fills at, `close` (by default) or `open` (#2092). With `open`, the rule acts at 09:30 New York time on day d, reads the daily bars to d − 1, and fills at d's open. The benchmark fills at the open too. It needs `horizon: daily` and USD tickers in equities, bonds or commodities. The tick and a portfolio fill at the close. So a `live` strategy can't have it, and no portfolio can hold one that does |
| `family` | optional: for a revision, the id of the first unit of the family that it revises (#1217). That unit has no `family` itself, so a revision of a revision names the same unit. The family's DSR counts every unit in it. A revision changes the rule's shape as often as its values, so `spec.family` can't find it: of the first 15 revisions, 8 had another shape from the unit they revised |
| `wanted` | optional: datasets that would make the strategy better, ranked on `/datasets/wanted/` (#1039). Each entry names `dataset`, `provider`, `access` (`free`, `key` or `paid`), `adds`, `expected`, and optional `cost` and `impact` (`high`, `medium` or `low`, by default `medium`) |
| `passive` | optional: the weights of a strategy that buys and holds, with no signal (#3933): see *Passive strategies*, below |
| `source` | optional: the paper or post that the strategy rests on, and its dates (#1342). `cite` names it as the write-up cites it, such as `Lucca and Moench (2015)`. `sample_end` is the last day of its data and `published` the day it was published. Give one or both, as the write-up states them, and never a guess. Each is a year, which means its 31 December, or an ISO date such as `2011-03-31`. The sample end can't be after the publication. The harness splits the backtest at the sample end, or at the publication when there is no sample end. It reports both sides in the record's `out of sample` section, and warns when the strategy's mean excess over its benchmark after the date isn't above 0. With fewer than 36 periods after the date, the warning says the span is too short to judge (`open_familyoffice/evaluation/out_of_sample.py`). The warning doesn't change the verdict. `scripts/backtest.py <id> --split-only` adds the split to a recorded backtest with no new run |
| `model` | optional: the pinned language model that a strategy calls (#800). `provider`, `id`, `released` (ISO date for `docs/soundness.md` O10) and `prompt_version` are hashed into the strategy's fingerprint. When set, `harness.evaluate` passes `uses_model=True` to `verdict.Case`, so the verdict reports the language-model leakage warning |

**Every strategy has a backtest.** `backtests/<id>.json` holds its verdict, its checks and its metrics, from `scripts/backtest.py`. A test fails while a strategy has none, or when the strategy changed since its run (the `work-an-issue` skill). The maintainer decided this on 2026-11-29.

The hourly tick pulls the data of a `prelive` or `live` strategy, and lets a `live` one act. A strategy goes `live` as a member of the pool that the climb finds (`docs/soundness.md` §6, S7), whatever its verdict label. The label alone isn't the ground. A person sets the status here, or the promotion of its portfolio does (*Portfolios*, below).

**Status and verdict (#3942).** A verdict can change when no one edits the strategy, because the decision rule changes or the strategy's family grows. `uv run python scripts/statuses.py` lists each strategy whose status and verdict disagree, from the records in `backtests/`:

| Status | Verdict now | What happens |
| --- | --- | --- |
| `live`, and a live portfolio holds it | not "paper trade" | It stays `live`, and its page says so. The portfolio's own verdict is the ground |
| `live`, and no live portfolio holds it | "rejected" | It goes back to `prelive` at once. `tests/test_statuses.py` fails until it does |
| `live`, and no live portfolio holds it | "candidate" | It stays `live` for 30 days from the commit that changed its verdict (`statuses.GRACE`). Then the `next-issue` preflight lists it, and it goes back to `prelive` unless a rerun gave "paper trade" |
| `prelive` | "paper trade" | It is listed. A person decides |

A strategy that goes back to `prelive` keeps its paper record. A betting strategy then places no new bet, and the tick still settles its open bets. A pull request that bumps `PROTOCOL_VERSION` puts the output of `scripts/statuses.py` in its body, and makes the demotions that are due.

### Passive strategies

A passive strategy holds fixed weights and reads no signal (#3933). It is a reference to compare with, and a core that a portfolio can hold. It has a `passive` block in place of a `rule`:

```yaml
tickers: [SPY, IEF]
benchmark: SPY
passive:
  weights: {SPY: 0.6, IEF: 0.4}
  rebalance: horizon
```

- **`weights`:** each ticker's share of the book. They name each of the strategy's `tickers`, are above 0 and sum to 1. Before a ticker lists, the listed ones share the book in proportion to their weights.
- **`rebalance`:** `horizon` trades back to the weights at each `horizon`. `none` buys once and lets the weights drift, and trades again only when a ticker lists. That is the harness's own buy and hold.
- **Dividends:** one with a known pay date is paid into cash. `horizon` reinvests it at the next rebalance. With `none` it stays in cash, as in the default buy and hold (#1903). So a fund that pays dividends takes `horizon`.
- **`benchmark`:** `SPY` when omitted. It can't be the only ticker that the strategy holds, because its excess would then be 0 at each time.
- **Other fields:** it takes none that needs a signal or a search, such as `parameters`, `edges`, `source`, `leverage` or `family`.
- **Verdict:** `reference`. It claims no edge, so it writes no trial to the ledger and no DSR counts it. The draw neither returns it nor counts it. Add one by an issue.

Choose the benchmark by what the strategy holds:

| It holds | Benchmark | Why |
| --- | --- | --- |
| anything but `SPY` alone | `SPY` | the default: the US stock market |
| `SPY` alone | `cash` | what the stock market pays over bills |
| `SPY` alone, against another asset | `GLD`, `IEF` or `EFA` | gold, 7-10 year Treasuries, or developed markets outside the US. No world equity fund is registered |

A benchmark is one ticker, so a 60/40 can't be one. `IVV` tracks the same index as `SPY`, so its comparison says nothing.

### The rule

A rule is data. `open_familyoffice/rules/spec.py` checks it when the registry loads, and `open_familyoffice/rules/interpreter.py` runs it. There is no `eval`, no Python and no import. An unknown operator or field stops the load. **Every number in a rule is the name of a parameter**, such as `window: lookback` with `lookback: 252` under `parameters`.

The canonical form is a YAML tree, and `registry/strategy.schema.json` gives its JSON Schema from `spec.GRAMMAR` (#643). Each of `score` and `when` may also be written as a short expression (`open_familyoffice/rules/expr.py`), which the loader compiles to the exact same tree before checking or hashing. Both forms below give the same `spec.family` and `spec.trial` hash:

```yaml
# Canonical tree form
parameters:
  lookback: 252
  holdings: 2
  calm: 20
rule:
  score:                       # read for each ticker
    return: {of: {price: {}}, window: lookback}
  when:                        # optional: hold a ticker only where this is true
    lt: {a: {series: {dataset: fred, symbol: VIXCLS}}, b: {value: {name: calm}}}
  sizing: {weights: equal, side: long, top: holdings}
```

```yaml
# Equivalent expression form (#643)
parameters:
  lookback: 252
  holdings: 2
  calm: 20
rule:
  score: return(price, lookback)
  when: series(fred.VIXCLS) < $calm
  sizing: {weights: equal, side: long, top: holdings}
```

In an expression, call any operator by its name (`return(price, lookback)`, `filed(revenue)`, `text(jaccard_full)`, `emotion(fear)`, `regime(markov)`, `calm(mixture)`, `cup(plays)`, `insider(buys)`, `series(fred.VIXCLS)`, `forecast(y, [x1, x2], window, ahead, step)`). An operator with no required field can be bare: `price`, `views` and `carry` are `price()`, `views()` and `carry()`. Use `<`, `<=`, `>`, `>=`, `and`, `or`, `not`, parentheses and `$parameter` for values. Bare numbers are refused.

The rule has four parts:

- `score`: a node, read for each ticker.
- `when`: an optional condition.
- `sizing`: how the scores become shares.
- `scale`: an optional node. After the sizing, each held ticker's share is multiplied by its value at that ticker, clipped to at most 1, so a scale can only shrink the book (#1532). A ticker whose scale has no value, or a value below one millionth (`regimes.scale.HELD`), isn't held: `calm` is often below 1e-100, and so small a position can't be traded. So `scale: calm(markov)` holds less as the market's calmest condition grows less likely.

A node is a mapping with one operator:

| Operator | Its fields | Its value |
| --- | --- | --- |
| `price` | `days` (optional): `all` or `weekdays`, which leaves out the weekend's bars. `dividends` (optional): `excluded`, the default, or `reinvested` (#1251) | the ticker's close. With `dividends: reinvested`, a total-return level: it starts at the first close, and moves by each bar's close plus the dividend on its ex-date, over the close before. The harness pays that return, so a rule on a fund that pays its return as coupons, such as a bond fund, ranks it on what it earns. It reads each dividend as known at the bar, never Yahoo's `Adj Close`, which later dividends adjust |
| `ticker` | `id` | another ticker's close (from the strategy's `tickers` or `reads`), on this ticker's bars: at each bar, its last close at or before that bar's time (#1188, #1411). So `ratio(price, ticker(SLV))` in a rule on GLD and SLV is the gold/silver ratio. Before the other ticker's first close, it has no value |
| `traded` | none | the ticker's close as it traded that day (#4813). A stored close is divided by each later split, so a reverse split makes the old closes look high. `traded` undoes each split after the bar. Use it for a floor in dollars, such as `traded >= $floor`. Use `price` for returns |
| `volume` | `units` (optional): `traded`, the default, or `quote` | the ticker's traded volume on each of its bars with a close, so it lines up with `price` bar for bar. `traded` is the units traded (shares, or coins), and `quote` is the units times the bar's close, in the ticker's quote currency. A bar with no volume gives NaN, so a comparison with it is false and the ticker isn't held. So `median(volume(quote), window) >= $floor` holds only a ticker whose median day traded at least `floor` in its currency |
| `series` | `dataset`, `symbol`, `field` (by default `value`) | a series that the strategy's `datasets` name, or the price series of one of its `tickers` or `reads` at its bars. `units.load` refuses a rule whose `series`, `before`, `after` or `during` node reads an unlisted source (#3614). Beside the ticker's bars, its last value visible at each bar (see *Offsets and clocks*) |
| `clock` | `zone`, an IANA time zone such as `America/New_York` | the start of the bar that the rule acts on, in hours of that zone: 14:30 is 14.5 (#1235). The rule's order fills at the close of that bar, and it holds the position to the close of the next bar. So a gate on 14:30 enters SPY at 15:30 and holds it to 16:00, and on a market open all day a gate on 15:00 holds 16:00 to 17:00. At an earlier bar, it reads the start of the bar after it. See *When a rule acts* |
| `month_end` | `days`: `weekdays` (Monday to Friday) or `all` | the count of days left in the calendar month of each of the ticker's bars, with the bar's own day: 1 on the month's last weekday (with `all`, on its last day). So `month_end(weekdays) <= $days` holds in the month's last `days` weekdays. The day is the bar's date in UTC. The count reads only the calendar, never which bars come later. There is no holiday calendar: an exchange holiday counts as a weekday. Good Friday, 29 March 2024, was the last weekday of March, so Thursday 28 March gives 2, not 1. A weekend bar after the last weekday gives 0. **Currency pairs:** a pair's daily bars have no Friday since August 2010, and its bar dated Sunday holds Friday's session (#933). So with `weekdays`, that bar counts as the Friday before it (#4811). `all` keeps the bar's own date |
| `month_start` | `days`, as for `month_end` | the count of days of the month up to the bar's day, with the bar's own day: 1 on the month's first weekday (with `all`, on its first day). With `month_end`, a rule acts at the turn of the month. With `weekdays`, a pair's daily bar dated Sunday counts as its Friday, as for `month_end` |
| `filed` | `field` (a key of `xbrl.NAMES`) | the ticker's XBRL fundamental field as filed by then. It is the last value, however old. For gross profit, read `gross_profit` and gate on `filed(gross_profit_complete) > 0`, not `revenue` less `cogs`, which can be a part of the cost (#1886) |
| `text` | `field` (a key of `filings.FIELDS`) | a measure of the ticker's own 10-K and 10-Q text in `sec-text`, such as `jaccard_full`, as filed by then (#1255) |
| `narrative` | `field` (`value`, `base_value`, `upside`, `failure_prob`, `p_bull`, `p_bear`), `terminal_growth`, `forecast_years` | Damodaran's fixed two-stage FCFF DCF valuation from the ticker's dated `sec-narrative` readings and point-in-time `sec-xbrl` base year (#800) |
| `views` | none | the daily views of the ticker's own English Wikipedia article, which its `wikipedia` field names, from `wikipedia-pageviews` (#1334). Beside the ticker's bars, as a `series` is: at each bar, the last day's views visible then. A day's views sit at the end of its UTC day and are public a day later (#964), so a daily rule that acts on day d reads the views of day d − 2. A ticker with no `wikipedia` field has no value, so it isn't held. A rule that reads `views` pulls each of its tickers' articles. So `ratio(mean(views, short), mean(views, long))` is a ticker's recent attention over its usual attention |
| `nav` | `field` (`value` or `gap`) | a closed-end fund's own net asset value, or the log of its price over it (#4585). The values are the `yahoo-finance` series `X<ticker>X`, such as `XPDIX` for `PDI`. Each bar reads the value of its own day. A bar with no value, or with a gap wider than 0.5, reads the last true value before it |
| `emotion` | `name`: one of `anger`, `anticipation`, `disgust`, `fear`, `joy`, `sadness`, `surprise` | a jump in one emotion in the news about the ticker, from its `gdelt` series (#1986). A day's score is the emotion's words per 1,000 words of the articles that mention the ticker (`docs/emotions.md`). Its jump is the score less the mean of the 60 days with a mention before it, over their standard deviation (`emotions.jumps`). A day is public at the start of the next UTC day. On the ticker's bars, each bar holds the largest jump made public after the bar before and by this bar, and 0 when none was. So `sum(gt(emotion(fear), $z), n) > $zero` holds a ticker for `n` bars from the first close after a jump. A ticker has no value before its 60th day with a score is public, so a run starts at the first bar where the rule can act (`ready.first_ready`, #1353). A rule that reads `emotion` reads each of its tickers' `gdelt` series, at hourly bars |
| `overnight_news` | none | how far the night's news about the ticker is above its normal nights, from its `gdelt` series (#2076, #2092). A night runs from 16:00 New York time on the bar's day to 09:30 on the next bar's day, and the newest bar's night ends at 09:30 today. Its count is the ticker's mentions per 96 batches that GDELT served. The value is ln(1 + count) less ln(1 + the mean count of the 60 nights before). It is 0, a normal night, when GDELT served under 90% of the night's batches, or when that mean is under 1. A ticker has no value until 40 nights have a count. It needs `fill: open`, because the night isn't over at any earlier decision |
| `log_range` | none | the log of the variance that the bar's high and low give, (ln high − ln low)² / (4 ln 2), by Parkinson's range estimator (#2092). A bar with no range gives no value |
| `log_hold` | none | the log of the variance from the bar's open to the next bar's open (#2600): ln(range variance + gap²). The range variance is that of `log_range`. The gap is ln((next open + next dividend) / close), so an ex-date isn't a fall. A `fill: open` position is held from one open to the next, so it carries this variance, and not only the session's range. The newest bar has no value until the next bar's open is known, so `panel_forecast` reads it as a `y`, not an `x`. A bar with no range gives no value |
| `regime` | `model`: `mixture` or `markov` | the market's condition, from 0 (the calmest) to 3, from `open_familyoffice/evaluation/conditions.py` (#328, #1532). The factors are FRED's VIX (`VIXCLS`) and the 10-year less 2-year Treasury spread (`T10Y2Y`), `conditions.FACTORS`, the ones the ticker profiles use. A factor row is made only on a date where both have a value, and it is public when its later value is public, as a `series` is. The model is fitted on an expanding window: on the first 252 rows, and again every 63 rows, each time on the rows before. A row's condition is the most likely one from the forward filter (`markov`) or the posterior (`mixture`), never the smoothed probabilities. So a condition never changes when later data come. The conditions are sorted by the variance of the factors in each, relative to the data's, so 0 is the least variable, not always the lowest VIX. On the ticker's bars, each bar holds the condition of the last row visible then. The bars before the first fit's first row is visible have no value: a `when` gate on them is false and the strategy holds bills, and a run starts at the first bar where the rule can act (`ready.first_ready`). A rule that reads `regime` or `calm` pulls both factors. The model and the condition are part of the rule, so each choice is its own family in the ledger, and a threshold is a parameter, so each value is a trial (#7) |
| `calm` | `model`: `mixture` or `markov` | the filtered probability of condition 0, from 0 to 1, read as `regime` is (#1532). So `scale: calm(markov)` sizes by it, and `calm(markov) > $p` gates on it |
| `cup` | `field`: `plays` or `loss` | the matches of the ticker's national team, which its `team` field names, in the finals of the World Cup, the UEFA Euro, the Copa América and the AFC Asian Cup, from its `international-results` series (#1912, `open_familyoffice/data/markets/cups.py`). `cup(plays)` is 1 at a bar when the team plays a match from the bar's date to the day before the next weekday, and the fixture is public by the bar's time, else 0. A rule acts at a bar and holds to the next close, so on a US fund's daily bars `cup(plays) > $zero` holds the session after each match: Wednesday's close to Thursday's for a Wednesday match, and Friday's close to Monday's for a weekend match. `cup(loss)` is 1 at the first bar that can see a loss of the team, else 0. A loss public before the ticker's first bar counts at no bar. A shoot-out decides a drawn elimination game. The data has dates, not kick-off times, so a result is public at 03:00 on the next day in the host's westernmost time zone. A fixture is public from the draw, or when the team's match before it is public, or for the first elimination game when the group stage's last result is public. A bar's date is its date in UTC. A ticker with no `team` is 0 at each bar. A rule that reads `cup` pulls each of its tickers' teams' series |
| `carry` | none | a currency pair's carry: its base short rate less its quote short rate, in percent a year, from the two series that the ticker's `rates: {base, quote}` names (#1415), the same series whose carry a held pair earns (`fxcarry`, #1081). Each rate is read beside the ticker's bars, as a `series` is: at each bar, its last value visible then, with FRED's estimated first releases (#1102, #1133). So at the bar the rule acts on, each rate is the value known then, and a revision published later isn't read. At an earlier bar of a window, as for a `series`, a value is the one known at the time of the reading. A ticker with no `rates`, or a bar where either rate isn't known yet, has no value, so the ticker isn't held. A rule that reads `carry` pulls each of its pairs' rates, as daily bars, so an hourly strategy can't read it yet. So `score: carry` with `sizing: {side: long_short, top: n}` holds the n pairs of highest carry long and the n of lowest short |
| `cot` | `report` (`legacy`, `disagg` or `tff`), `field` (a column or net position of that report) | the ticker's own CFTC Commitments of Traders report (`cftc-cot` symbol `<report>.<ticker>`), read as a `series` from each report's release (#1398). Inside a pure-COT node such as `mean(cot(legacy, comm_net), 52)` or `lag(cot(legacy, comm_net), 1)`, offsets count the ticker's weekly COT reports. The CFTC publishes two a week from 14 December 2026, and a read keeps the Friday one only (#3979). Beside a bar input, it aligns to the last report visible at each bar. A ticker outside `cot.MARKETS`, or without that report, has no value and isn't held. A rule that reads `cot` pulls each covered ticker's report automatically |
| `real_exchange_rate` | none | the real effective exchange rate of a currency pair's base currency, from the series that the ticker's `real_exchange_rate` names (#5079). It is an index that rises when the currency gains real value against its trading partners. It is read as a `series`, so inside a node with no bar input, such as `return(real_exchange_rate, months)`, offsets count its monthly values, as known at the bar. It says nothing about the quote currency, so rank only pairs with one quote currency by it. A ticker that names no series has no value and isn't held. A rule that reads it pulls each pair's series automatically |
| `member` | `index` (such as `sp100`) | 1 while the ticker is a member of the index as known then, else 0 |
| `gap` | `hours`, `hold` | the change across the newest break in the ticker's bars: ln(the close of the first bar after the break / the close of the last bar before it). A break is a time of at least `hours` hours between two bars with a close. The value is there at the first bar after the break and the `hold` − 1 bars after it, and at other bars there is none, so a comparison with it is false and the ticker isn't held. `hold` is a whole number, at least 1. A currency pair's hourly bars from Yahoo stop on Friday at about 21:00 UTC and start on Sunday at 23:00 UTC. So with `hours: 24`, the break is the weekend or a holiday, and `gap(hours, hold) > $big` holds a pair after a weekend gap up (`open_familyoffice/overnight/gaps.py`) |
| `before`, `after` | `dataset`, `symbol`, `hours`, `field` (optional) | 1 when an event of the series falls in the next `hours` hours (`before`) or in the last `hours` hours (`after`), else 0 (#644). With `field`, only an event whose `field` isn't 0 counts. At the newest bar, the hours count from the time that the rule acts. At an earlier bar, as under `sum` or `lag`, they count from that bar's time, which for a daily bar is the start of its day. So don't read them at an earlier bar beside that bar's return: use `during` |
| `during` | `dataset`, `symbol`, `hours`, `field` (optional) | 1 at the bar whose return holds the event, else 0: the event falls after the close of the bar before, and at or before this bar's close. `hours` is the length of a bar, 24 for daily bars and 1 for hourly ones, because a bar's time is its start. The span is the same at every offset. So `sum(during(macro-calendar, release.50, day, released), hold) > $zero` holds for `hold` bars after each payroll release, also after a weekend. The first bar has no value. An event after a stock's session ends but before midnight counts at that session's bar |
| `since` | `event` (`distribution` or `earnings`) | calendar days, at each of the ticker's bars, since its latest event as known then. `distribution` is the spinco's Form 10 distribution date as filed by then. `earnings` is the ticker's latest 8-K Item 2.02 release with a seasonal EPS change, at the time that `earnings` gives it: the release's first reacting close, or later when its quarter's EPS was filed later (#2354). The next release sets the count back to 0. So `since(earnings) >= $open` holds a ticker in the days before its next release, and closes it at that release. A ticker before its first release has no value. Only `distribution` chooses a changing universe for the survivorship check |
| `value` | `name` | a parameter's value |
| `return`, `mean`, `median`, `min`, `max`, `sum`, `zscore`, `volatility`, `downside`, `skewness`, `efficiency` | `of`, `window` | over the child's last `window` bars. `return` is the change over the window, and `volatility` is the standard deviation of one-bar changes. `downside` is their downside deviation at a reference of 0: the root of the mean, over all the changes in the window, of each fall's square, with 0 for a rise (#4907). It is 0 when no bar fell, so a `ratio` over it then has no value. `skewness` is the moment coefficient of skewness of the same one-bar changes: their third central moment over the cube of their standard deviation, both with the count as the divisor (#2029). It needs a window of 3 or more, and changes that are not all the same. `efficiency` is Kaufman's efficiency ratio: the absolute net change over the sum of absolute one-bar changes (#1302). It is undefined when that sum is 0. A window with a NaN, such as a bar with no `volume`, gives NaN for `mean`, `sum`, `median`, `min` and `max` |
| `lag` | `of`, `bars` | the child, `bars` bars back, on the child's clock |
| `period_first` | `of`, `months` | the child at the first bar of the current block of `months` calendar months (#2470). The blocks count from January, so 12 gives the calendar year and 1 the calendar month, and `months` must divide 12. A bar is in the block of the time that the rule acts on it: the start of the next bar, or now for the newest bar, as `clock` reads. So on the first tick of a year, the bar of 31 December starts the year's block. When the ticker's first bar is in the block, it is the block's first bar. So `score: period_first(volatility(price, window), year)` with `top` keeps the same holdings for a whole year. A currency pair's daily bar dated Sunday counts as its Friday, as for `month_end`, so the bar of a month's last Thursday doesn't start the next month's block when that month ends on a Friday (#4811) |
| `period_min` | `of`, `months` | the child's lowest value from the first bar of the current block, as for `period_first`, to this bar. So `scale: gt(period_min(ratio(price, period_first(price, month)), month), $floor)` sells a holding for the rest of its month once its close falls below `floor` of its close at the month's first tick. `scale` acts after `top`, so the holding's share is kept in cash |
| `ratio`, `difference` | `a`, `b` | a / b, or a − b |
| `gt`, `lt`, `ge`, `le` | `a`, `b` | 1 when the comparison is true, else 0 |
| `crosses_above`, `crosses_below` | `a`, `b` | 1 when a crosses b on the last bar |
| `and`, `or` | `of`, a list | 1 or 0 |
| `not` | `of` | 1 or 0 |
| `band` | `of`, `open`, `close`, `window` | the side that a position holds when it opens at one line and closes at another: 1 for long, −1 for short, else 0. The long side opens when the child is above `open`, and closes when it is at or below `close`. The short side is the mirror image, below −`open` and at or above −`close`. The lines keep 0 ≤ `close` < `open`. The state is found from the last `window` bars, so a side also closes when the last bar past `open` is `window` bars ago. So `score: band(zscore(price, n), open, close, hold)` with `side: sign` keeps a position from a large stretch to its return, and doesn't trade each time that the child crosses one line |
| `kin` | `of`, `to` (a list), `samples`, `least`, `span` | the place in `to`, from 0, of the node that the ticker moves with most closely (#4585). It compares `samples` changes over `span` bars each, by their correlation. A node with fewer than `least` changes in common isn't compared. The answer is set at each calendar month's first week-end, and holds for the month |
| `within` | `of`, `by`, `least`, `open`, `close`, `weeks` | the ticker's signed share in a book that compares it only with its group (#4585). `by` gives the group, such as a `kin`, and a group with fewer than `least` tickers is left out. At each week's last bar, the book buys the tickers whose percentile of `of` is at or below `open`, and sells short those above 1 − `open`. A position closes when its percentile crosses `close`, such as 0.5. Each side of a group has the group's share of the tickers. The book is played again from its last `weeks` weeks. It is read at the newest bar only. Use it as the `score`, with `weights: score` and `side: balanced` |
| `offering` | `of`, `to` (a list), `where`, `wait`, `least`, `slots`, `share`, `samples`, `few`, `span`, `fee` | the ticker's signed share in a book of hedged shorts in issuers that sell rights to their holders (#4813). It reads `sec-edgar/rights-offerings`, and each ticker's `sec-edgar` source gives its issuer's CIK. A short of `share` opens at the close of session number `wait` after the later of the first prospectus and the record date. It closes at the close of the expiry date, or of the last weekday before it. A later prospectus moves the expiry of an open offer. An offer is left out when it would last fewer than `least` weekdays, when `slots` shorts are open, or when `where` is false at the bar before the short opens. Each short is hedged with the funds of `to`, written as `ticker(ID)`. Their sizes come from one regression of the changes of `of` on those of the funds, with no size below 0. It reads `samples` changes over `span` bars each, up to the bar before the short opens, and it needs `few` of them. A change of `of` past 20% counts as 20%. The funds must be among the strategy's `tickers`. The harness charges each short the yearly `fee` to borrow, from the day that an offer's terms are known to its expiry (`costs/offer_fees.py`). It is read at the newest bar only. Use it as the `score`, with `weights: share` and `side: sign` |
| `listing` | `of`, `to` (a list), `where`, `until`, `most`, `slots`, `share`, `samples`, `few`, `span`, `fee`, `size` (optional) | the ticker's signed share in a book of hedged shorts in newly listed stocks (#4865). It reads each ticker's own series in `alpha-vantage-listing-fees`: one bar on its last session before day 100 from its listing, with the fee to borrow that its options show. A short of `share` opens at the next session's close, and closes at the close of the first weekday on or after day `until`. A stock is left out when its fee is over `most`, when `slots` shorts are open, or when `where` is false at the bar before the short opens. The hedge is that of `offering`, but it reads `samples` log changes that overlap, and it needs `few` of them. With `size: drift`, each position moves with its price after it opens, so the rule trades it only to open and to close. With `size: fixed`, the default, the rule trades it back to `share`. The harness charges each short its stock's fee, and at least `fee` a year (`costs/offer_fees.py`). It is read at the newest bar only. Use it as the `score`, with `weights: share` and `side: sign` |
| `exp` | `of` | e to the power of the child |
| `panel_forecast` | `y`, `x` (a list), `from` (a day, as 20230103), `least`, `step` | the ticker's next `y`, from one regression over all the strategy's tickers (#2092). A sample is a ticker's `x` at one bar and its `y` at the next bar. The fit has an intercept, and it reads every sample since the day `from`. It needs `least` days, and it is made again every `step` days. The days are those of the ticker with the most bars since `from`. It is read at the newest bar only, so it can't be under a window or a `lag` |
| `rank`, `percentile` | `of` | the ticker's rank of the child across the strategy's tickers, from 1 for the lowest. The percentile is the rank over the count |

`sizing` has these fields:

| Field | What it is |
| --- | --- |
| `weights` | `equal`; `score`, the distance of the score from 0 (long and sign) or from the mean (long-short); `inverse_volatility`, 1/σ of one-bar changes over `window`; or `share`, where each score is the ticker's signed share itself (#4813). `share` needs `side: sign` and no `top`. It scales the book down when the shares add up to more than `gross`, and never up |
| `side` | One of four. `long` holds long only. `long_short` holds half the gross long and half short. `sign` holds each ticker long if its score is above 0 and short if below, so one ticker can be held either way. With `sign`, each side's share of the gross is its share of the tickers held. `long` doesn't filter on the score: without `top`, it holds every ticker, also one with a score below 0. `equal` and `inverse_volatility` weights don't read the score. So a rule that holds only the tickers with a positive score needs a `when`, such as `when: return(price, lookback) > $zero` (#1870) `balanced` picks the sides as `sign` does, and gives each side half the gross, however many tickers it holds (#4585) |
| `top` | optional: hold the best `top` scores long, and with `long_short` or `sign` the worst `top` short. Without it, `long_short` holds every ticker above the mean long and every one below it short |
| `window` | the bars that `inverse_volatility` and `target_volatility` read |
| `cap` | optional: a cap on each share, from 0 to 1. The rest stays in cash |
| `gross` | optional: the gross exposure, from 0 to 10 (by default 1), and at most the strategy's `leverage` |
| `target_volatility` | optional: an annual volatility. The interpreter scales the book down to it on its last `window` bars, and never up |

**Offsets and clocks (#1074).** A node reads its children at an offset of some bars back, and a windowed operator reads several offsets. In a node that reads the ticker's bars (`price`, `ticker`, `clock`, `month_start`, `month_end`, `period_first`, `period_min`, `insider`, `views`, `emotion`, `carry`, `since`, `before`, `after` or `during`), an offset counts the ticker's bars with a close. A `series` there is read on those bars: at each bar, its last value that was visible at that bar's time, from the series' vintages (`vintages.released`). The newest bar reads what is visible now. So `zscore(ratio(price, series(fred.CPIAUCSL)), 1260)` divides each of 1,260 closes by the CPI that was public then. A node that reads only series, such as `return(series(fred.CPIAUCSL), months)` or `lag(series(fred.UNRATE), bars)`, counts each series' own values, also below a node on the ticker's bars. There it sees only the values visible at the bar's time. A value is the one known now, so a later revision shows, as a later split shows in the prices. `filed`, `earnings` and `member` still count their own values. FRED's vintages start late (#1102). ALFRED's first vintages of a series hold all the history before them, such as each DGS observation before 2005. So each observation from before a FRED series' first vintage gets an estimated first release: its own time plus the series' usual publication lag, the median lag of the observations from the first vintage on. This is a model of the past, not a record of it. The estimate is never before the observation's own time, and never after the first vintage that holds it. A series with fewer than 12 observations from its first vintage on (`vintages.MIN_LAGS`) has no estimate, and has no value on the bars before its first vintages. The same estimate decides what the strategy reads now (#1133). In a backtest, the strategy's data at a time holds each value from its estimated first release (`vintages.estimate`), so the first vintage does not hold back the newest value. The tick reads at the real time, when every stored value is public. The harness reads its own FRED series by the same rule (`vintages.estimated`, #1130, #1144): the bill rate (DTB3) and the pairs' short rates (`cash.known_rates`).

**When a rule acts (#1001, #1235, #1262).** The harness acts at the start t of each bar. The rule reads the bars closed by t, and `clock` reads t. Its order fills at the close of the bar that starts at t, and the position is held to the close of the next bar. So the fill is one bar after the newest close that the rule reads. A rule can't read the bar that it fills at. On SPY, a rule that acts at 14:30 reads the bars to the 13:30 bar, whose close is at 14:30. It fills at 15:30, and holds to 16:00. A rule that acts on the 15:30 bar fills at 16:00 and holds over the night to the close of the next 09:30 bar. A daily rule is the same: it acts on day d, reads the bars closed by d's start, and fills at d's close. With `fill: open`, it acts at d's 09:30 New York open, still reads the daily bars to d − 1, and fills at d's open (#2092). The hourly tick runs at minute 7 of each hour, so it can't act at a bar's start. For every horizon and for portfolios, the tick records the same decision and the same fill as a backtest, after the bar closes (`tick.act_strategy`, `tick.act_portfolio`). When no bar closed since its last record, as out of a session or on a weekend, it records nothing. A prediction-market strategy's `step` decides at each 00:00 UTC, or at each hour when it is hourly, as in its replay. The tick records that decision once, after the time, from the trades known at the time (`contract_paper.act`, #1755). A prediction-market strategy may also read the series that its `datasets` names, such as FRED's GDPNow nowcast. At each decision its `step` gets each one's bars as they were known then, in `params["signals"]`, by its series (`event_contracts.SignalFeed`). An hourly strategy gets a series' hourly bars, each from the end of its hour.

The interpreter reads only the bars up to now. A ticker whose score or condition has no value yet, from too few bars or a division by 0, is not held. The shares' absolute values never sum to more than the strategy's `leverage` cap (1 by default). The strategy rebalances once each `horizon`.

**The trial's identity:** `spec.family(rule)` hashes the rule's normal form, with its parameters' names. `spec.trial(rule, parameters)` adds their values. So two specs that differ only in a value are two trials of one family (#7).

**A new operator:** when the grammar can't say a rule, add the operator to the interpreter in its own PR, with tests of each new path. The loop may merge such a PR when every check passes. Don't write code for one strategy.

**The exception:** a rule that no operator can say, such as a call to a language model, needs the maintainer's agreement. Such a strategy has no `rule`, and its code is `open_familyoffice/strategies/<id>.py`, with each `-` of its id as `_`.

## Portfolios

`registry/portfolios/<id>.yaml` is a pool of strategies that work together for a better risk-return.

| Field | What it is |
| --- | --- |
| `name` | its name as people read it |
| `description` | what it combines, and why |
| `status` | `prelive`, `live` or `retired`, as for a strategy. `scripts/promote.py` opens the PR that changes it by rule (below) |
| `strategies` | at least one `strategy` (an id), each with an optional `weight` |
| `weighting` | optional: `equal`, `inverse_volatility`, `hrp`, `shrunk_min_variance`, `shared_pool` or `regime`, when no strategy has a fixed weight (#612, #614, #1427, #3126) |
| `window` | the bars that a windowed weighting (`inverse_volatility`, `hrp`, `shrunk_min_variance`) reads, at least 2, and only with it |
| `cap` | optional, and only with `shared_pool`: the most capital that one strategy takes, a share above 0 and at most 1 (#1427) |
| `buffer` | optional: a trading buffer on the portfolio's net weights, a share above 0 and at most 1 (#1640). A held net weight stays when its target differs from it by at most `buffer` times its size, as a strategy's `rule.sizing.buffer` does (#1429). The backtest compares the target with the weight drifted to the bar, and the tick with the last targets drifted by the prices since. A kept weight never takes the gross exposure past the larger of 1 and the target's own |
| `pool` | optional, and only with `shared_pool`: the pool's budget, sizes and gates (#3485, below) |
| `regime` | with the `regime` weighting, and only with it: the condition and the two sets of weights that it switches between (#3126, below) |
| `chosen_by_results` | optional: the ISO 8601 date when the portfolio's members were chosen by their own results (#4253). Such a portfolio can't earn `"paper trade"` (or be promoted) until its returns after that date pass the paper-trade checks on their own. A portfolio older than the rule sets it too (#4834) |
| `wanted` | optional: datasets that would make the portfolio better, ranked on `/datasets/wanted/` (#1039). Same fields as a strategy's `wanted` |

**Rerun a portfolio with its strategies** (#4880). A portfolio's record keeps each strategy's returns alone, and the strategy has its own record. `tests/test_check_portfolio_members.py` fails when the two disagree by day: when more than 3 days have one side in bills and the other invested, or when more than 5% of the days differ. So a PR that reruns a strategy also reruns each portfolio that its new returns take over a limit. Find them with `uv run python scripts/check_portfolio_members.py`. If the rerun must wait, or the portfolio's clock or capital explains the gap, list the sleeve in `scripts/portfolio_members.yaml` with its reason.

**The best portfolio goes live by rule** (#1708, #1835). It replaces the live one when its verdict is "paper trade" and it has led the ranking for 4 weeks (`home.LEAD`). There is one exception (#4834). Suppose that the `member selection` check alone keeps the live portfolio from "paper trade", because its spec sets `chosen_by_results`. Then a portfolio with a lower Sharpe ratio doesn't replace it (`home.kept_live`). The rule compares the ratios that the ranking counts, so a pool with fixed sizes has the ratio of its past-only revision. The home page says when this rule holds a portfolio back. The `next-issue` preflight checks this, and `scripts/promote.py --open` opens one PR. The PR sets the portfolio and each of its strategies to `live`, and the old live portfolio to `retired`. A strategy of the old portfolio stays `live` while another live portfolio holds it. It goes back to `prelive` when a prelive portfolio holds it, and else it is `retired`.

Give every strategy a weight, or none. Weights are positive and sum to 1. With no weights and no `weighting`, each strategy has an equal share.

With a windowed weighting, each strategy's trailing `window`-bar book returns come strictly from past closes up to `now`:

- `inverse_volatility` weights active strategies by $1/\sigma$ (diagonal volatility only).
- `hrp` clusters active strategies by single-linkage correlation distance and allocates across splits by inverse cluster variance without inverting the covariance matrix (López de Prado, 2016, #600).
- `shrunk_min_variance` applies Ledoit and Wolf (2004) linear shrinkage toward the constant-correlation target and solves long-only minimum variance (Jagannathan & Ma, 2003, #619, #620). It doesn't read the cost of a trade. A version that does is not a weighting here, because it did not beat the others by enough (`docs/analyses/convex-weighting.md`, #3784).

With `shared_pool`, each strategy asks for the gross exposure of its targets now, at most `cap`. When the requests sum to 1 or less, each strategy gets its request, and the rest stays in bills. When they sum to more, each request is scaled down pro rata so that they sum to 1. The rule reads only the targets now, so it has no window (`portfolio_weights.shared_pool`).

A betting, contract or mixed portfolio can weigh by `shared_pool` too (#3482). Its sleeves have no targets in one run, so it reads each sleeve's run alone (`pooling.sleeve_pool.pooled`). At the start of each of its own periods, a sleeve asks for its exposure over the period, at most `cap`. It keeps what it gets until the period ends, because a placed bet or a held position can't be cut halfway. The requests made at one time share the capital that no running sleeve holds, pro rata when they ask for more. So a sleeve that is seldom in the market, such as a rule that bets on a few match days, holds capital only on those days. A move of money between two venues is free and immediate in this model.

The `pool` block states what the climb over every kind finds (#3485). Each field is optional:

| Field | Meaning |
| --- | --- |
| `budget` | the capital that the pool shares, as a multiple of the portfolio's own: above 0 and at most 10, and 1 by default |
| `sizes` | by strategy: the factor on its exposures and returns, above 0, and 1 by default |
| `risks` | by strategy, in place of a size: its target volatility a year, above 0 and at most 1 (#3668, below) |
| `warm_up` | with `risks`, and only with it: the days after its first position before a strategy with a risk has a size |
| `risk_days` | with `risks`, and only with it: the calendar days over which the volatility sums the returns, 2 or more and below `warm_up` (#4820). Without it, the volatility is of daily returns |
| `first` | a list of strategies that the pool serves before the others when its capital is short (#4859). Name the ones that are dear to resize. The others share what those leave |
| `gates` | by strategy: the one regime of `registry/regimes.yaml` in which the pool holds it. With no gate, the pool holds it in every regime |
| `search` | the search that found the pool: `trials`, the candidate pools that the climb scored, and `variance`, the variance of their Sharpe ratios a year. `climb-pool --out` writes both. The deflated Sharpe ratio counts them, so a climbed pool must state them |

A change to a gate's rule changes the portfolio's fingerprint, so its backtest must run again.

A size in `sizes` that comes from a strategy's whole record knows the future. With `risks`, the size is the target over the strategy's volatility so far (`pooling/past_sizes.py`, #3668):

- The volatility is of the strategy's daily returns over the bills. It reads the days from its first position to the day before the one on which the period starts.
- With `risk_days`, the volatility is of the returns summed over that many calendar days, in overlapping windows. A day with no return counts as zero. A price that lags its assets hides risk from one day's return, and a longer sum shows it.
- The size is 0 until `warm_up` days after the first position.
- A new size takes effect only when it is more than 5% away from the size in use (`pool_spec.BAND`). Each change pays the venue's cost of the money that it moves.

A portfolio with `risks` can't be `live` yet. Its paper trade would read only paper records, which are too short to size from.

The hourly tick paper trades a live portfolio with a `pool` block from its members' own paper records (`pooling/paper.py`). Each member paper trades alone, and the pool's record combines them by the pool's rule. The tick writes a period once, after the record of every member covers it. So the pool's record is as late as its slowest member's.

A climbed pool's page shows its climb from `backtests/climbs/<id>.json`. Write that file with `climb-pool <id> --out`, and commit it with the portfolio.

With `regime`, the `regime` block has these fields:

| Field | Meaning |
| --- | --- |
| `ticker` | the registered ticker whose bars clock the condition. It need not be tradable, and the portfolio never trades it |
| `when` | the condition, in the rule grammar of a strategy (`spec.py`), for example `zscore(series(fred.VIXCLS), window) > $threshold`. Give `when` or `blend`, not both |
| `blend` | in place of `when`: a node of the rule grammar whose value, clipped to [0, 1], is the weight `b` on `then`, for example `difference($one, calm(markov))`. The portfolio holds `b × then + (1 − b) × otherwise` (#3274) |
| `datasets` | optional: the series that the condition reads, as a strategy's `datasets` |
| `parameters` | optional: the condition's named parameters, as a strategy's |
| `horizon` | optional: the bars that the condition reads, `daily` by default |
| `hold` | optional, with `when` only: the fewest decisions that a new state is kept, 1 or more (1 by default) |
| `then` | the weights while the condition holds: some of the portfolio's strategies, each 0 or more, summing to 1 |
| `otherwise` | the weights while it doesn't hold, in the same form. YAML reads `on` and `off` as true and false, so the block doesn't use them |

The registry reads the condition as a strategy on `ticker` that holds it while the condition holds, so the condition reads only data published before each decision (`switching.regime.read`). The portfolio reads it each time its finest strategy is due, and a new state is kept for `hold` decisions (`switching.regime.Switch`). Before the condition can be read, it doesn't hold. A record keeps the share of decisions in the `then` state (`regime on share`) and the number of changes (`regime switches`). The registry reads a `blend` as the `scale` of a strategy that holds `ticker`, so the signal's target is `b`, and the portfolio reads it at each decision with no switch (#3274). For a blend, `regime on share` is the mean of `b`, and `regime switches` is the sum of its changes, in full switches. In paper trading, each line of the portfolio's ledger has a `regime` field with the state and the decisions since it was last set. The next tick rebuilds the switch from that line. The first paper decision runs the switch over the past decisions in the store, so it starts in the backtest's state (`switching.paper`, #3272).

A strategy whose spread can't be read yet, or is 0 (as in cash), gets weight 0. If no strategy has positive spread, the weights fall back to equal. The harness (`portfolios.combined`) and the hourly tick use the same rule (`portfolios.weights`).

A `live` portfolio holds only `live` strategies. So a strategy that a live portfolio holds can't be retired, or go back to prelive, until the portfolio retires or drops it. A `prelive` portfolio holds no `retired` strategy. A `retired` portfolio may hold any strategy.

## Regimes

`registry/regimes.yaml` holds the market regimes that the climb over every kind of strategy can gate a strategy by (`open-familyoffice climb-pool`, #3484). Each regime is a rule on one stored series, with no fitted parameters, and a reason. A `zscore-above` or `zscore-at-most` rule compares the last value's z-score over the last `window` values with `level`. A `change-above` or `change-at-most` rule compares the last value less the value `window` values before it with `level`. Write a regime here before a climb reads it. A regime added after a climb is a new trial of every pool that it gates.

## Evaluations

An evaluation is the record of how a strategy or a portfolio performed, and how far to trust it (`open_familyoffice/evaluation/evaluation.py`). The harness (#87) writes it, not a person, so it lives in the store, not in this folder: `evaluations/<kind>/<id>.jsonl`, one record per line, oldest first.

| Field | What it is |
| --- | --- |
| `kind`, `unit` | `strategies` or `portfolios`, and the unit's id |
| `at` | when the evaluation was made, an ISO 8601 time with its zone |
| `start`, `end` | the period of returns that it covers |
| `trials` | the number of trials behind the unit, from the trial ledger (#7), at least 1 |
| `metrics` | each metric's `value` and its standard error `se`, or `null` where no error is known (#8) |
| `checks` | each check's `name`, whether it `passed`, and the `reason` |
| `verdict` | `rejected`, `candidate` or `paper trade` (#12), or `reference` for a passive strategy (#3933) |

A change to the decision rule makes earlier evaluations out of date. The hourly run on Modal evaluates at most 3 strategies in all (`open_familyoffice/autoeval.py`, #3954, #4327). Live strategies go first, whether new or out of date. After them, new and out-of-date prelive strategies alternate. A rejected strategy that isn't live keeps its old evaluation, and the site shows its record in `backtests/`.

## The trial ledger

Every version of a strategy is one trial in the ledger (`open_familyoffice/evaluation/trials.py`), rejected ones included. A version is the strategy's fingerprint. A second run of one version, on newer data or under a newer decision rule, replaces its trial and adds none (#3954). An evaluation's `trials` comes from the ledger's count, never from the author (#7). The harness's evaluate call (#87) is the only writer, so a run can't skip it.

A trial holds the strategy, its `parameters`, its design `choices` and who ran it. The choices are the dates, the cleaning, the frequency, the weighting, the window lengths, and each candidate signal with its sign and weight rules. A strategy revised after a failed test is a new trial. A `planted` trial, such as a look-ahead oracle that tests the harness, is kept but not counted.

The store keeps the ledger in `trials/<family>.jsonl`, one row per run, and each trial's return series in `trials/<family>/<number>.json`. The newest row of a number is the trial. The family is what DSR and PBO count within: the strategy's `family`, or its id when it has none (#1217). A scratch store has no ledger, so `scripts/backtest.py` reads the other units of the family from their records in `backtests/`, each one's returns put on the run's own periods (`backtests.recorded_family`). The ledger gives the evaluation the count, each trial's Sharpe ratio for DSR, and the returns on their shared times for PBO, SPA and StepM.
