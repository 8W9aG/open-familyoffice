---
ticker: NQ
written: 2026-12-11T08:30:00Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  The E-mini Nasdaq-100 future on CME, a contract on 100 of the largest non-financial
  companies listed on Nasdaq. Our copy is Yahoo's spliced front contract, with daily bars
  from 2000-09-18: it lost 79% in the dot-com crash, took until 2014 to come back, and in
  this quarter fell as much as 20% from its record close of 2026-10-06. The strategies that hold it
  hold it with ES and Treasury futures, and only the risk-parity books that add gold and
  copper are candidates.
sources:
  - https://en.wikipedia.org/wiki/Nasdaq-100
  - https://en.wikipedia.org/wiki/E-mini
  - https://en.wikipedia.org/wiki/NASDAQ_futures
  - https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
  - "Registry dataset yahoo-finance, series NQ=F (daily bars of the continuous front contract, 2000-09-18 to 2026-12-10)"
  - "Registry dataset cftc-cot, series legacy.NQ and tff.NQ (CFTC market code 209742, open_familyoffice/data/macro/cot.py)"
  - registry/tickers/NQ.yaml
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
---

## 1. What it is

`NQ` is the E-mini Nasdaq-100 future (`registry/tickers/NQ.yaml`). It is a contract on the Nasdaq-100 index, which holds 100 of the largest non-financial companies listed on the Nasdaq stock exchange. A company needs a primary listing on Nasdaq and an average daily traded value of at least $5 million. Nasdaq weights the members by their float-adjusted market value, with a cap of 24% on the largest. It rebuilds the index each year after the close of the third Friday in December. These facts come from Wikipedia's Nasdaq-100 page, which cites Nasdaq's methodology of 30 April 2026. Nasdaq's own pages did not load for this report.

**Contract.** One contract is $20 times the index (`registry/tickers/NQ.yaml`). The tick is 0.25 of an index point, or $5. Contracts expire each March, June, September and December. They trade almost 24 hours a day, from Sunday afternoon to Friday afternoon (Wikipedia's E-mini and NASDAQ futures pages). A Micro E-mini, `MNQ`, is $2 times the index, with a tick of $0.50. The registry does not have it. CME's own pages did not load for this report, so it gives no last trading day, settlement price or margin from CME.

**Size, liquidity and costs.** At the last stored close of 25,834.75, one contract is worth about $517,000, and a micro contract about $52,000. The median day of the last 252 bars traded about 573,000 contracts. Do not trust the volumes of the last bars (section 3). `ibkr-us-futures` (`open_familyoffice/costs/costs.py`) charges $0.85 a contract, about 0.02 basis points of one contract's value. Its notes say that exchange and clearing fees may be extra. A position held through an expiry also pays for a roll: one contract sold and the next one bought.

**Tax (`open_familyoffice/costs/tax.py`).** These are the model's rules for a gain on a future:

- **US (2026):** Section 1256. The model taxes 60% of the gain at the long-term rate and 40% at the short-term rate, whatever the holding period.
- **UK (2026/27):** the capital gains rate, after the yearly exemption.
- **Australia (2026-27):** the net capital gain is income. A contract lives for about three months, so a trade rarely reaches the 12 months that the discount needs.
- **New Zealand (2026-27):** every gain and loss is income.
- **UAE (2026):** no personal tax on gains.

The harness does not cover tax on short positions, so a long-short result is before tax.

## 2. Who runs it

Not applicable: `NQ` is a future. CME Group lists it (`registry/tickers/NQ.yaml`), and Nasdaq, the index provider, runs the Nasdaq-100 that it tracks (section 1).

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` (`NQ=F`) | Daily bars of the front contract, from 2000-09-18, and about two years of hourly bars | One contract after another with no adjustment, and no stated roll day (#464) |
| `cftc-cot` (`legacy.NQ`, `tff.NQ`) | Weekly positions by type of trader, from 1999 (legacy) and June 2006 (financial traders) | Futures only, so it leaves out options and the ETF that tracks the same index |

- **History:** 6,624 daily bars from 2000-09-18 to 2026-12-10. No gap is longer than 7 days. The longest is 6 days, from 2001-09-11 to 2001-09-17, when the US exchanges closed after the attacks of 11 September.
- **The roll.** Yahoo joins the contracts with no adjustment (`registry/tickers/NQ.yaml`). For an equity index future the jump at a switch is small. The market prices the next contract above the expiring one by about three months of the bill rate, less the index's dividends. So the series is close to the index's price, without dividends. In the store, take the part of `NQ`'s daily return that its beta to `SPY` does not explain. On days 15 to 21 of the expiry months, its standard deviation is 0.94%. On the same days of other months, it is 0.79%. That fits a jump near the expiry, but the store has no single contracts to prove it.
- **The last bars.** The bar for 2026-12-10 shows 23,462 contracts, against a median of about 573,000 a day over the last 252 bars. Its close of 25,834.75 is −3.90% on the day, and `SPY` fell 2.93% the same day, so the move looks real but the volume does not. The bars for 2026-12-08 and 2026-12-09 show the same volume, 574,933, which is very likely a copy. There is also a bar on Sunday 2026-12-06 with 17,726 contracts. So do not use the last bars' volumes.
- **Thin bars:** 11 bars have no volume.
- **Splits, dividends and survivorship:** a future has no split or dividend. The index changes its members each December, so it has no survivorship bias of its own. But the registry has no list of its members as known then.
- **Costs in the harness.** The registry gives `NQ` no quoted `spread`. So the harness takes its spread from a range estimate. The write-up of `index-futures-overnight` says that this measures volatility on hourly bars, not the spread. It also says that an E-mini's quoted spread is one tick, a fraction of a basis point. The costs of every strategy in section 6 are therefore likely overstated.

**What our copy cannot show, and better sources:**

- **Single contracts and a stated roll** (`norgate-futures`, Norgate Data, paid, high): they would remove the roll jumps.
- **Quotes and trades** (`databento-cme`, Databento, paid, high): they would give the real spread, and minute bars for the intraday rules of #2250 and #2264.
- **The index's members and weights as known then** (Nasdaq, paid, medium): a rule on the December reconstitution needs them.

## 4. How it behaves

These numbers come from `scripts/ticker_profile.py NQ` through 2026-12-10. They describe the past and test nothing. The roll jumps of section 3 are in them.

- **Return and risk:** the series rose 7.74% a year, at a volatility of 25.75%. Its Sharpe ratio over bills was 0.35 ± 0.20.
- **Largest loss:** 78.99%, from 2000-09-20 to 2002-10-09, the end of the dot-com bubble. The series passed its 2000 level again only on 2014-07-01, 4,283 days after the low. Later falls were smaller: 53.9% from 2007-10-31 to 2008-11-20, 35.3% from 2021-11-19 to 2022-11-03, 28.2% from 2020-02-19 to 2020-03-23, and 22.5% from 2025-02-19 to 2025-04-08.
- **Shape:** the skew is +0.24 and the kurtosis 11.43, against 3 for a normal distribution. The tail exponents are 2.65 ± 0.15 for losses and 2.42 ± 0.13 for gains. Both tails are heavy, and the gains' tail is the heavier one.
- **Autocorrelation:** at lag 1 the daily return is −0.056, against a standard error of 0.012, so a day's move partly reverses the next day. At lags 5 and 21 the values are −0.009 and −0.022. Absolute returns show 0.277, 0.315 and 0.237 at lags 1, 5 and 21, so volatility clusters strongly.
- **Calendar:** Friday has the only negative weekday mean (−0.031% ± 0.041%), and Wednesday the highest (+0.071% ± 0.046%). April has the highest monthly mean (+0.119% ± 0.076%) and February the lowest (−0.073% ± 0.064%). No mean is two standard errors from zero, in a table of 18 means.
- **Market conditions:** by `VIXCLS` and `T10Y2Y`, the daily mean was +0.097% ± 0.023% in condition 1, the calmest, and +0.061% ± 0.027% in condition 2. It was −0.315% ± 0.189% in condition 3 (4.3% of days) and −0.073% ± 0.082% in condition 4, with daily standard deviations of 3.19% and 2.37%.
- **Benchmarks:** the correlation with `SPY` is 0.864, with a beta of 1.16 ± 0.02. With `AGG` it is −0.009, with `GLD` 0.066 and with `BTC-USD` 0.266.
- **Dependency graph:** the latest build has no usable edge.

**Year by year against SPY.** From the store's closes, `NQ` fell in 2000 (from 18 September), 2001 and 2002 by 35.0%, 33.3% and 37.7%, against 9.7%, 11.8% and 21.6% for `SPY`. It beat `SPY` by most in 2020 (+47.2% against +18.3%), 2023 (+54.4% against +26.2%) and 2009 (+53.3% against +26.4%). It lost more than `SPY` in 2022 (−32.5% against −18.2%) and 2008 (−42.4% against −36.8%). In 2026 through 2026-12-10 it is up 1.5% against 4.0%. Its 2026 low was 23,139.75 on 2026-03-30, and its record close was 31,483.25 on 2026-10-06. From there it fell 20.2% to 2026-11-20. The last close is 17.9% below the record.

**The largest moves.** The events happened at the same time as the moves. This report did not test that they caused them. The events of 2008, 2020 and 2025 are general knowledge, and no source was read for them. "Not checked" means that no source was read for that day.

| Date | NQ | SPY | Event at the time |
| --- | ---: | ---: | --- |
| 2020-03-16 | −10.84% | −10.94% | The Covid crash |
| 2008-10-15 | −10.03% | −9.84% | The financial crisis |
| 2020-03-12 | −9.85% | −9.57% | The Covid crash |
| 2008-09-29 | −9.72% | −7.84% | The financial crisis |
| 2001-01-02 | −8.72% | −1.81% | The end of the dot-com bubble, not checked |
| 2001-03-28 | −8.18% | −2.76% | The end of the dot-com bubble, not checked |
| 2001-01-03 | +16.70% | +4.80% | Not checked |
| 2008-10-13 | +13.72% | +14.52% | A rebound in the financial crisis |
| 2008-10-28 | +12.56% | +11.69% | A rebound in the financial crisis |
| 2025-04-09 | +11.86% | +10.50% | Not checked |

In 2000 and 2001, `NQ` moved two to four times as much as `SPY` on its largest days. Since 2008 its largest days have been market days, with `SPY` moving about as much.

## 5. What drives it

1. **The US equity market.** The correlation with `SPY` is 0.864 and the beta 1.16. Most of the risk is the market's.
2. **A few large technology companies.** The index holds only Nasdaq-listed non-financial companies, weighted by market value, with a cap of 24% on the largest (section 1). So its return depends on fewer and larger companies than `SPY`'s. Its beta to `SPY` is 1.16, and in 2000 to 2002 it lost far more than `SPY` (section 4).
3. **Rates and the discount rate.** The two worst years after 2002 were 2008 and 2022. In 2022 the bill rate (`DTB3`) rose and `NQ` lost more than `SPY`, and `AGG`'s correlation with it over the whole sample is close to zero. A long-duration equity index is likely to react more to a change in rates. This report did not test it.
4. **Volatility.** Volatility clusters (section 4), and the mean daily return was negative in the two turbulent conditions. [Volatility-Managed Portfolios](../literature/volatility-managed-portfolios.md) scales by last month's variance. The project tested two rules that time `ES` and `NQ` on `VIXCLS` (section 6), and the harness rejected both. Giot (2005, #1539) and Banerjee, Doran and Peterson (2007, #1538) on implied volatility and later index returns have open review issues.
5. **Positions of traders.** `cftc-cot` holds the positions of dealers, asset managers and leveraged funds in `NQ` from June 2006. Wang (2003, #1830) relates such positions to later returns of S&P 500 futures, and has an open review issue.
6. **Crude oil.** Driesprong, Jacobsen and Maat (2008, #1557) find that a rise in oil predicts lower stock returns. `nasdaq-futures-after-oil-falls` tested it on `NQ`, and the harness rejected it.

**Literature.** Reviews that the project has:

- [A Tug of War: Overnight versus Intraday Expected Returns](../literature/overnight-intraday-tug-of-war.md): night returns and day returns each persist and reverse each other.
- [Market Intraday Momentum](../literature/market-intraday-momentum.md): the first half-hour of SPY predicts its last half-hour.
- [Time Series Momentum](../literature/time-series-momentum.md) and [A Century of Evidence on Trend-Following](../literature/century-of-trend-following.md): the past year's return predicts the next month's, across futures.
- [Leverage Aversion and Risk Parity](../literature/leverage-aversion-risk-parity.md): the source of the risk-parity family in section 6.
- [The Impact of Volatility Targeting](../literature/impact-of-volatility-targeting.md): volatility targets cut the tails of equity returns.

Open issues with no review yet: #1557, #1539, #1538 and #1830 above. Also #2264, a re-test of a VWAP rule on one-minute `NQ` bars, and #2250 on the `NQ` open.

## 6. What the project knows

Fifteen strategies and two portfolios hold `NQ`. One strategy trades it alone. The table gives the net results in `backtests/`, from runs to 2026-12-08, 2026-12-09 or 2026-12-10.

| Strategy | Holds | Start | Net return a year | Net Sharpe | Largest loss | Verdict |
| --- | --- | --- | ---: | ---: | ---: | --- |
| `futures-risk-parity-commodities-vol-target` | ES, NQ, ZN, ZB, GC, HG at 10% volatility | 2001 | 7.2% | 0.56 | −30.0% | candidate |
| `futures-risk-parity-commodities` | ES, NQ, ZN, ZB, GC, HG by inverse volatility | 2001 | 5.4% | 0.55 | −20.6% | candidate |
| `time-series-momentum-futures-slots` | Eight CME futures long in trend, fixed slots | 2001 | 5.4% | 0.54 | −15.7% | **rejected** |
| `time-series-momentum-futures-slow` | Seven CME futures long in trend | 2001 | 5.5% | 0.48 | −17.6% | **rejected** |
| `time-series-momentum-futures-long` | Eight CME futures long in trend | 2001 | 5.1% | 0.46 | −15.1% | **rejected** |
| `futures-risk-parity-broad-commodities` | ES, NQ, ZN, ZB and 15 commodities | 1998 | 7.2% | 0.40 | −43.5% | **rejected** |
| `time-series-momentum-futures-vote` | Eight CME futures, a vote of three trends | 2001 | 4.2% | 0.40 | −22.6% | **rejected** |
| `futures-risk-parity-slow-weights` | ES, NQ, ZN, ZB, slower weights | 2001 | 3.9% | 0.34 | −22.2% | **rejected** |
| `futures-risk-parity-trend-filter` | ES, NQ, ZN, ZB while in trend | 2001 | 3.7% | 0.31 | −11.7% | **rejected** |
| `futures-risk-parity-vol-target` | ES, NQ, ZN, ZB at 10% volatility | 2000 | 4.4% | 0.30 | −28.3% | **rejected** |
| `futures-risk-parity-unlevered` | ES, NQ, ZN, ZB by inverse volatility | 2000 | 3.6% | 0.29 | −21.8% | **rejected** |
| `index-futures-vix-spike` | ES and NQ for a week after a VIX spike | 2000 | 3.0% | 0.14 | −42.4% | **rejected** |
| `index-futures-vix-fade` | ES and NQ once a VIX spike fades | 2000 | 2.2% | 0.08 | −25.1% | **rejected** |
| `nasdaq-futures-after-oil-falls` | NQ after crude fell | 2000 | 0.2% | 0.01 | −52.8% | **rejected** |
| `index-futures-overnight` | ES and NQ from 16:00 to 09:00 | 2024 | −4.9% | −0.68 | −19.9% | **rejected** |

The Sharpe ratios in this table are the records' own. The summaries of the write-ups give some of them against a benchmark in another way, such as the excess over bills.

- **Risk parity** (`family: futures-risk-parity-vol-target`): the four-contract book of equity and Treasury futures did not beat its benchmarks. It failed at a volatility target, unlevered, with slower weights and with a trend filter. Adding gold and copper made it a candidate. Adding 15 commodities instead did not.
- **Trend following** (`family: time-series-momentum`): each long-only rule beat bills' 1.8% a year, and the harness rejected each. The portfolio `futures-monthly-trend-sides-equal`, which holds `time-series-momentum-futures-slots` with a long-short trend book, is a candidate.
- **Timing on VIX** (`family: index-futures-vix-spike`): both rules beat bills, but their Sharpe ratios are far below `ES` and `NQ` bought and held.
- **`nasdaq-futures-after-oil-falls`**, the one rule on `NQ` alone, held `NQ` 44.9% of the time. Costs took 69% of its Sharpe ratio before costs. It beat `NQ` before 2008, the paper's year, and not after it. It beat it mostly by being out of parts of the falls of 2000 to 2002 and 2008.
- **`index-futures-overnight`** has only Yahoo's two years of hourly bars. Its write-up says that its costs are likely overstated (section 3). The portfolio `futures-hourly-clock-hrp`, which holds it with two other hourly futures rules, is **rejected**.

**Earlier draws.** Eight explore draws on futures suggested `NQ`. `draw-1202052531` led to `index-futures-overnight`, `draw-1202035742` to `futures-risk-parity-vol-target` and `draw-1203020814` to `index-futures-vix-spike`. The others led to strategies without `NQ`, such as `commodity-value` and `copper-gold-treasuries`. `draw-1211080830`, this one, is the first research draw on `NQ`.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-10, `NQ` fell 15.8%, from 30,698.75 to 25,834.75. The index's record close was 31,224.69 on Tuesday 2026-10-06 (Wikipedia's Nasdaq-100 page, from Yahoo Finance's history). The series' record close in section 4 is on the same day.

The five largest sessions of the quarter, from `scripts/ticker_news.py NQ`:

| Session | NQ | Less `SPY` |
| --- | ---: | ---: |
| 2026-10-30 | −3.48% | −1.70% |
| 2026-11-05 | −6.35% | −1.94% |
| 2026-11-20 | −5.54% | −1.90% |
| 2026-11-23 | +6.69% | +1.98% |
| 2026-12-10 | −3.90% | −0.97% |

Each return is the whole session's. On each of these days `NQ` moved in the same direction as `SPY`, and about twice as far. This report found no source that gives the news of these days: the news sites that it tried did not load. So it names no cause.

The Federal Reserve's Open Market Committee met on 8 and 9 December 2026, with projections (https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm). Its statement comes out at 14:00 ET, during the session, so the session of 2026-12-09 took it. `NQ` rose 0.64% that day. This report did not read the statement.

Sentiment: not applicable. `gdelt` has no series for `NQ`.

### Ahead

Known events from 2026-12-11 to the end of 2027Q1 (2027-03-31):

- **The index's reconstitution:** by the rule in section 1, after the close of Friday 2026-12-18. This report did not find Nasdaq's announcement of the names that join or leave.
- **Contract expiries:** the December 2026 and March 2027 contracts expire in this span. This report did not find their dates from CME. Expect a possible roll jump in our series near each one (section 3).
- **The Federal Reserve:** the Committee's tentative meetings are on 26 and 27 January 2027 and on 16 and 17 March 2027, the second with projections. The minutes of the December meeting come out three weeks after it (https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm).

This report found no notice of a change to the contract or of a delisting.

## 8. Ideas

None of these is evidence of an edge. Each idea comes after a read of the whole history, so a test counts as a trial and splits at `data_through`.

- **Register the quoted spread first.** Give `NQ` and `ES` a `spread` in the registry, from a quote source, so that the harness stops charging a range estimate (section 3). Then rerun `index-futures-overnight` and `nasdaq-futures-after-oil-falls`. This is a fix to costs, not a strategy. Refuted if the rerun's costs do not fall. `data_through: 2026-12-10`.
- **Leveraged funds' positions.** Each week, after the release, hold `NQ` when leveraged funds' net position in `tff.NQ` is below its mean over the past three years. Hold bills otherwise. A crowded short may unwind. Source: Wang (2003, #1830), on S&P 500 futures, which needs its review first. Test it from June 2006. Refuted if `NQ`'s mean weekly return in the weeks held is not above its mean in the other weeks. Also refuted if the rule fails the deflated Sharpe ratio. `data_through: 2026-12-10`.
- **Fade a large day.** At lag 1 the daily return is −0.056 (section 4). Hold `NQ` for one day after a fall of more than two standard deviations of the past month, and bills otherwise. Source: the numbers block of this report, which is in-sample, so the test splits at `data_through` and counts as a trial. Refuted if the next day's mean return after such falls is not above zero after costs. `data_through: 2026-12-10`.
- **The December reconstitution.** After the close of the third Friday in December, index funds and the futures' fair value move to the new members. Hold `NQ` long against `ES` short from the announcement to the reconstitution, or the reverse. See whether `NQ` less `ES` moves more in that window than in other weeks. Source: the index rule of section 1, with Madhavan (2003, #1367) on the Russell reconstitution as the nearest study in the project's queue. Refuted if the spread's mean return in those windows is not different from its mean in other windows of the same length. `data_through: 2026-12-10`.
