---
ticker: SLV
written: 2026-12-29T00:12:00Z
quarter: 2026Q4
data_through: 2026-12-24
driver: ""
summary: >-
  iShares Silver Trust, a US-listed fund whose price follows silver. It moves with gold, but
  about one and a half times as far, and its losses are much deeper. It more than doubled in
  2025, peaked in January 2026 and has since lost over 60% of that peak. Almost every rule that
  times it was rejected, and the best one holds it only while it is cheap against gold.
sources:
  - registry/tickers/SLV.yaml
  - https://www.ishares.com/us/products/239855/ishares-silver-trust-fund
  - open_familyoffice/costs/costs.py
  - open_familyoffice/costs/tax.py
  - open_familyoffice/offshore_funds/__init__.py
  - "Registry dataset yahoo-finance, series SLV (5,198 daily bars, 2006-04-28 to 2026-12-24), and series GLD, SPY, DBB and SI=F"
  - "Registry dataset cftc-cot, series legacy.SI (to 2026-12-18)"
  - "Registry dataset fred, series DFII10 (to 2026-12-22) and DTWEXBGS (to 2026-12-18)"
  - "scripts/ticker_news.py SLV, run on 2026-12-29 for the sessions in section 7"
  - docs/tickers/GLD.md
  - docs/tickers/DGS2.md
  - docs/tickers/COT-GC.md
---

## 1. What it is

`SLV` is the iShares Silver Trust. It trades on NYSE Arca in US dollars, and the registry marks the venue as regulated (`registry/tickers/SLV.yaml`). This report ran without web access. So it gives no prospectus terms: not the fee, the custodian, the size of the trust or the price that sets its net asset value.

**It follows silver.** Our data show this without the prospectus. The weekly returns of `SLV` and of the silver future `SI` have a correlation of 0.982. In every calendar year but 2025 the two returns are within two points of each other.

- **Liquidity:** in the 252 sessions to 2026-12-24, the median volume was 21.4 million shares a day, or about $1.19 billion.
- **Spread:** 2 basis points from 2024-01-01, checked on 2026-12-01. Before 2024 the harness estimates the spread from the bars' ranges.
- **Commission:** $0.005 a share, with a minimum of $1 (`ibkr-us-stocks` in `open_familyoffice/costs/costs.py`). At the last close of $38.30 that is about 1.3 basis points.

**Tax** (`open_familyoffice/costs/tax.py`, `open_familyoffice/offshore_funds/__init__.py`):

- **UK:** `SLV` is not on HMRC's list of reporting funds. So the project taxes a gain on it as income, not as a capital gain. `GLD` has been a reporting fund since 2011-10-01, so its gains are capital gains. A UK holder can thus keep less of the same gain from silver than from gold.
- **US:** the model taxes `SLV` like a share. [GLD](GLD.md) explains that a long-term gain on a gold trust is a gain on a collectible, with a higher maximum rate, and #2739 asks for that fix. This run has no source that says whether `SLV` is treated in the same way.
- **Australia:** the 50% discount applies to a gain on shares held for 12 months.
- **New Zealand:** a gain from trading is income.
- **UAE:** there is no personal tax on the gain.

## 2. Who runs it

The fund's name and its page show the iShares brand. This repo has no filing that names the sponsor's officers, the trustee or the custodian, so this section names none of them. The project has no `sec-edgar` or `sec-insiders` series for `SLV`.

## 3. The data

| Dataset | What it gives | Main limit |
| --- | --- | --- |
| `yahoo-finance` | Daily bars, from 2006-04-28 | The close is a New York close, not the price that sets the net asset value |
| `alpha-vantage-intraday` | Hourly bars | Only the hours in which the fund trades, while silver itself trades for longer |
| `gdelt` | No series for `SLV` | No news count |

- **History:** 5,198 daily bars, with no gap over 7 days. The longest is 5 days, over the New Year of 2007.
- **Splits and payouts:** one split, 10 for 1 on 2008-07-24, which the stored prices already include. The close and the adjusted close are equal on every bar, so the store has no payout.
- **Survivorship:** the fund has traded for the whole sample, so its own history has no such bias. The choice to study it does, because it is the silver fund that lasted.
- **A short history for a slow asset.** The sample starts in 2006. It holds two great rises and two great falls, so any rule on silver's long swings has very few independent cases.

Better sources to consider:

| Dataset | Provider | Access | What it adds | Impact |
| --- | --- | --- | --- | --- |
| Spot silver and gold from the 1970s | A price vendor. #3337 lists Alpha Vantage's gold and silver spot | key | More swings of the gold-to-silver ratio | high |
| Ounces held and shares outstanding, daily | iShares | free | Flows into the fund | medium |
| Net asset value, daily | iShares | free | The premium or discount of the price | medium |

## 4. How it behaves

These figures come from `scripts/ticker_profile.py SLV` and from the same stored bars, through 2026-12-24. They describe the past and test nothing.

- **Return and risk:** 5.06% a year at a volatility of 33.54%. The Sharpe ratio over bills is 0.27 ± 0.22, which is not clearly above zero. Gold had a ratio of 0.49 over a slightly longer span ([GLD](GLD.md)).
- **Largest loss:** 76.28%, from 2011-04-28 to 2020-03-18. The recovery took 2,037 days from that low, into October 2025.
- **Now:** at $38.30 the fund is 63.7% below its closing peak of $105.60 on 2026-01-28.
- **Shape:** the skew is −1.02 and the kurtosis is 14.83, against 3 for a normal distribution. The tail exponents are 2.50 ± 0.16 for losses and 3.03 ± 0.19 for gains, so the loss tail is the heavier.
- **Autocorrelation:** −0.002, −0.018 and +0.001 at lags of 1, 5 and 21 days, against a standard error of 0.014. A day's return says almost nothing about the next. Absolute returns show 0.166, 0.188 and 0.149, so volatility clusters.
- **Calendar:** Wednesday has the highest daily mean (+0.138% ± 0.060%) and Thursday the lowest (−0.082% ± 0.067%). January has the highest monthly mean (+0.234% ± 0.119%) and June the lowest (−0.134% ± 0.095%). These are the extremes of 17 means, so they are no evidence of a pattern.
- **Market conditions:** in the four conditions of `VIXCLS` and `T10Y2Y`, every daily mean is within 1.6 standard errors of zero.
- **Benchmarks:** the daily correlation with `GLD` is 0.801, with a beta of 1.45 ± 0.03. With `SPY` the correlation is 0.237 (beta 0.41 ± 0.04), with `AGG` 0.158 and with `BTC-USD` 0.158.
- **Dependency graph:** the latest build has no usable edge into or out of `SLV`.

**The link to stocks changes.** The weekly correlation with `SPY` was 0.29 from 2006 to 2012, 0.02 from 2013 to 2019 and 0.38 from 2020 to 2026. The weekly correlation with gold stayed near 0.8 in all three spans.

**The main phases:**

| Year | `SLV` | `GLD` | `SPY` |
| --- | ---: | ---: | ---: |
| 2008 | −23.8% | +4.9% | −36.8% |
| 2009 | +47.7% | +24.0% | +26.4% |
| 2010 | +82.5% | +29.3% | +15.1% |
| 2013 | −36.3% | −28.3% | +32.3% |
| 2020 | +47.3% | +24.8% | +18.3% |
| 2025 | +144.7% | +63.7% | +17.7% |
| 2026 to 2026-12-24 | −40.5% | −16.1% | +9.4% |

- **2008:** silver fell with stocks while gold rose. So silver was no safe haven in that crash.
- **2009 to April 2011:** silver rose from its 2008 low of $8.85 to $47.26. Then it fell for nine years.
- **2020:** it fell to $11.21 on 2020-03-18, and ended the year up.
- **2025 and January 2026:** it rose from $64.42 at the end of 2025 to $105.60 on 2026-01-28, or 64% in under a month.
- **2026-01-30:** it fell 28.54% in one session, its worst day. Gold fell 10.27% and `SPY` 0.30%. It fell another 15.77% on 2026-02-05. The project's data hold no dated cause for either day.

Eight of the ten worst days came in 2008, 2011, 2020 and 2026. Its best day was +14.42%, on 2008-09-17. In the last 252 sessions its volatility was 64%, about twice its long-run level.

**The gold-to-silver ratio.** The price of `GLD` over the price of `SLV` had a low of 3.17 on 2011-04-28 and a high of 12.55 on 2020-03-18. Those are the dates of silver's 2011 peak and 2020 low. It was 4.68 at the peak of 2026-01-28, and it is 8.68 now. Its mean over 756 bars is 8.10.

## 5. What drives it

- **Gold.** Silver shares most of its moves with gold, and moves further. So what drives gold also drives silver, and [GLD](GLD.md) covers real yields and safe-haven demand.
- **The dollar.** The weekly correlation of `SLV` with the broad dollar index (`DTWEXBGS`) is −0.51, stronger than gold's −0.44. This is a same-week link, not a forecast.
- **Real yields.** The weekly correlation with the change in the 10-year real yield (`DFII10`) is −0.21, weaker than gold's −0.28.
- **Industry.** The weekly correlation with the base metals fund `DBB` is 0.44. That fits a metal that industry also buys, but it doesn't prove the cause. Huang and Kilic (2019) read the price of gold over platinum as a gauge of crash risk, and #2216 asks for that review. `silver-cheap-against-gold` carries the idea over to silver.
- **News.** Elder, Miao and Ramchander (2012) study macroeconomic news and metal futures, and #1112 asks for that review.
- **Traders' positions.** Kang, Rouwenhorst and Tang (2020) study short-term and long-term premiums for hedgers and speculators, and #1107 asks for that review. Two units tested the short-term one on silver, and both were rejected (section 6).
- **Volatility.** Baur (2012) finds that gold's volatility rises more after gains than after losses ([review](../literature/asymmetric-volatility-gold.md)). The review could not read the paper's part on silver.
- **Commodity funds as a class.** Gorton and Rouwenhorst give the long-run facts for futures ([review](../literature/commodity-futures-facts.md)).

## 6. What the project knows

Most units that trade `SLV` hold it as one of three to six commodity funds. Every verdict here is from `backtests/`. None of the units reached "paper trade" on its own.

**Silver alone:**

| Unit | Rule | Sharpe | `SLV` held | Verdict |
| --- | --- | ---: | ---: | --- |
| `silver-cheap-against-gold` | Hold while the gold-to-silver ratio is above its three-year mean, monthly | +0.40 | +0.32 | candidate |
| `slv-nasdaq-silver-year-trend` | Hold while Nasdaq-100 futures and silver are both up over a year | +0.28 | +0.28 | rejected |
| `slv-follows-nasdaq-futures-weekly` | Hold in the week after Nasdaq-100 futures rose | −0.22 | +0.27 | rejected |
| `silver-hedgers-extreme-weeks` | Follow the hedgers' largest weekly trades | −0.32 | +0.27 | rejected |
| `slv-follows-eem-shock-band-hourly` | Follow large hourly moves of `EEM` | −0.51 | +0.28 | rejected |
| `silver-hedgers-weekly-trades` | Follow the hedgers' weekly trades | −0.72 | +0.27 | rejected |
| `slv-follows-eem-hourly` | Follow each hourly move of `EEM` | −7.11 | +0.26 | rejected |

- **The candidate is weak evidence.** `silver-cheap-against-gold` cut the largest loss from 76% to 54%. But its timing was no better than a random exposure of the same size (p = 0.30). It rests on a few swings of the ratio, and it gained by being out for most of 2026.

**Silver against gold or a miner:**

- `gold-silver-ratio-hourly`, `gold-silver-ratio-hourly-close-at-mean` and `gold-silver-ratio-hourly-formation-gate` trade the ratio within hours. `gold-silver-ratio-weekly-rotation` switches between the two each week. `gold-into-silver-after-stock-crash` moves from gold to silver after a crash. All were rejected.
- `au-slv-gold-miner-silver-duel` holds the stronger of `AU` and `SLV`. It was rejected, with a Sharpe ratio of +0.02 against +0.37 for the pair held.

**Baskets with silver as one member:**

- **Candidates:** `commodity-etf-turbulent-fall-exit-hourly` sells each fund only while that fund is both turbulent and falling (+0.43 against +0.30). `commodity-open-interest-growth-or-treasuries` holds commodity funds or Treasuries by the growth of open interest (+0.37 against +0.20).
- **Metals:** `metals-etf-weekly-reversal` and its six revisions were rejected.
- **Momentum and trend:** `commodities-etf-momentum`, `commodity-etf-trend-filter`, `commodity-etf-52-week-high`, `commodity-etf-frog-in-the-pan`, `time-series-momentum-long-commodities` and `time-series-momentum-commodities-gated` were rejected. So were the other commodity members of the `time-series-momentum` family.
- **Macro signals:** `commodities-in-inflation`, `commodities-breakeven-trend`, `commodities-industrial-production`, `commodities-m2-liquidity-trend`, `commodities-while-unemployment-falls`, `commodity-etfs-dollar-falling-quarter` and `commodity-etfs-financial-conditions` were rejected.
- **Risk and shape:** `commodity-etf-low-volatility`, `commodity-etf-skewness`, `commodity-etf-max-weekly`, `commodity-etf-risk-parity-quarterly` and `commodity-etf-vol-target-hourly` were rejected.
- **Hours:** `commodity-etf-intraday-momentum`, `commodity-etf-hourly-shock-reversal`, `commodity-etf-same-hour-periodicity` and `precious-metals-overnight` were rejected. Costs took far more than the signal gave, with Sharpe ratios as low as −41.61.

**Portfolios** that hold silver through one of these strategies:

- `commodities-daily-four-drawn-rules-shared-pool` is a **paper trade**, and has a [paper](../../papers/commodities-daily-four-drawn-rules-shared-pool/README.md). Its metals sleeve is `metals-etf-weekly-shock-uptrend`.
- `commodities-monthly-four-signals-minvar`, `commodities-weekly-three-sleeves-equal` and `options-quarterly-trend-switch-two-hedges` are **candidates**.
- The others were rejected, such as `commodities-hourly-minvar` and `commodities-monthly-momentum-season-equal`.

**Earlier draws.** This is the first research draw on `SLV`. Earlier research draws in this market chose `GLD`, [USO](USO.md) and [DCOILWTICO](DCOILWTICO.md). In the rejected units above, two failures repeat. Fast rules paid too much in costs, and slow rules missed part of silver's few great rises.

## 7. This quarter

### The quarter's news

From 2026-09-30 to 2026-12-24 the fund fell from $54.51 to $38.30, or 29.7%. Gold's fund fell 12.7%, the base metals fund `DBB` 16.7% and `SPY` 2.9%. The high was $55.45 on 2026-10-06, and the low was $36.84 on 2026-11-24.

This run read no news. It names an event only where the project's data or reports date one. The returns come from `scripts/ticker_news.py SLV`, against `SPY` and against `GLD`.

| Session | What the project's data show | Return | Less `SPY` | Less `GLD` |
| --- | --- | ---: | ---: | ---: |
| 2026-10-14 | September CPI at 8:30 ET, before the open | −6.11% | −5.03% | −4.63% |
| 2026-10-22 | No dated event | −5.59% | −4.41% | −2.96% |
| 2026-10-28 | FOMC holds its range at 14:00 ET, during the session | −0.20% | −0.55% | −0.53% |
| 2026-10-30 | No dated event | −5.67% | −3.90% | −2.20% |
| 2026-11-04 | No dated event | +5.17% | +3.52% | +1.49% |
| 2026-11-18 | The first session after gold's 14-month low, late on 2026-11-17 ([GLD](GLD.md)) | −4.55% | −4.24% | −1.35% |
| 2026-11-20 | No dated event | −6.74% | −3.10% | −3.06% |
| 2026-11-23 | No dated event | +5.25% | +0.54% | +2.10% |
| 2026-11-24 | The quarter's low | −5.32% | −4.83% | −3.05% |
| 2026-11-27 | No dated event | +6.20% | +4.58% | +4.08% |
| 2026-12-09 | FOMC raises its range by 25 basis points at 14:00 ET, during the session | +4.40% | +4.34% | +2.05% |
| 2026-12-10 | November CPI at 8:30 ET, before the open. The quarter's largest fall | −7.62% | −4.69% | −3.49% |
| 2026-12-14 | No dated event | −3.99% | −2.88% | −2.40% |

The dates of the CPI and FOMC events are those of [DGS2](DGS2.md).

- **An event on the same day is not a cause.** Two of the large falls came on CPI days, but most large moves have no event in our data.
- **The dollar rose.** The broad dollar index went from 120.97 on 2026-09-30 to 125.88 on 2026-12-18, or 4.1%. The 10-year real yield did not rise: it went from 2.93% to 2.86% on 2026-12-22. So the dollar fits silver's fall this quarter, and the real yield does not.
- **Speculators sold.** Their net long in silver futures fell from 25,444 contracts in the report of 2026-09-25 to 13,527 in that of 2026-12-18 (`COT-SI`). That is 12.0% of open interest. The low was 12,627 on 2026-12-11.
- **Sentiment:** not applicable. `gdelt` has no series for `SLV`.

### Ahead

From 2026-12-24 to the end of 2027Q1 (2027-03-31):

- **FOMC statements:** 2027-01-27 and 2027-03-17, at 14:00 ET ([DGS2](DGS2.md)).
- **CPI:** 2027-01-13, 2027-02-11 and 2027-03-10, at 8:30 ET, before the open ([DGS2](DGS2.md)).
- **Traders' positions:** the CFTC now reports twice a week, on Wednesday and Friday ([COT-GC](COT-GC.md)).
- **The future:** the harness rolls `SI` from the March to the May contract on 2027-02-26, the last business day of February (`registry/tickers/SI.yaml`).
- **The ratio rule:** the gold-to-silver ratio of 8.68 is above its three-year mean of 8.10. If that lasts to the start of January, `silver-cheap-against-gold` holds `SLV`.
- **The fund:** the project's data hold no notice of a split, a closure or a change of terms. This run could not check for one.

## 8. Ideas

**Hindsight.** Each idea comes from the full history to 2026-12-24, and none is evidence of an edge. All of them have seen the peak and the fall of 2026.

- **Hold silver only while the dollar is not rising.** Hold `SLV` while `DTWEXBGS` is no higher than 63 days earlier, else bills. Decide monthly, with the index as it was known that day. Source: section 5, and `gold-dollar-trend`, which failed with the same idea on gold. Refuted if its Sharpe ratio after costs and tax does not beat `SLV` held, or if a random exposure of the same size does as well. `data_through: 2026-12-24`.
- **Sell silver only when it is very dear against gold.** Keep `SLV` until the ratio of `GLD` to `SLV` is one standard deviation below its three-year mean, and return at the mean. It should miss less of a great rise than `silver-cheap-against-gold`, and it is a trial in that family. Source: section 6. Refuted if it does not beat that unit's Sharpe ratio, or if one swing gives most of its gain. `data_through: 2026-12-24`.
- **Size silver by its own volatility.** Hold `SLV` at a target of 15% a year, from its last 63 days, with no leverage and a band against small trades. Source: section 4, where volatility clusters, and the review of [volatility targeting](../literature/impact-of-volatility-targeting.md), which finds no gain in the Sharpe ratio for commodities. Refuted if the largest loss is no smaller than that of a fixed holding with the same mean exposure. `data_through: 2026-12-24`.
- **Ask base metals to agree.** Hold `SLV` only while `DBB` and `GLD` are both up over 126 days, else bills. Source: section 5, where silver moves with both. Refuted if it does not beat the same rule on `GLD` alone, because then the industrial half adds nothing. `data_through: 2026-12-24`.
