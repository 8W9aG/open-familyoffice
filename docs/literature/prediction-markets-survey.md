# Prediction Markets

**Citation.** Justin Wolfers (Stanford Graduate School of Business, from July 2004 the Wharton School, and NBER) and Eric Zitzewitz (Stanford Graduate School of Business). "Prediction Markets". NBER Working Paper 10504, May 2004, "Prepared for the Journal of Economic Perspectives". [nber.org/papers/w10504](https://www.nber.org/papers/w10504). The published version is in the *Journal of Economic Perspectives* 18(2), 2004, pp. 107–126, [doi.org/10.1257/0895330041371321](https://doi.org/10.1257/0895330041371321). The issue's citation matches it, but I didn't read the published text. Data came from the Iowa Electronic Markets, TradeSports, NewsFutures and Goldman Sachs. The paper has no disclosure beyond NBER's standard note.

**Status.** **Planned.** #425 lists "prediction-market mean reversion" as a candidate, and #540 reviews the sources of Kalshi and Polymarket history that any such strategy needs. The repo lists prediction markets as a market (`units.MARKETS`), but it has no ticker or dataset for one yet.

**Read.** Read on 2026-11-29 from the NBER working paper, 28 pages, extracted with `pdftotext` in reading order and in its layout. The AEA's own PDF refused the download. A subagent read the whole text, with the layout copy for the tables. I checked 16 of its quotes and two tables against the text. The figures came through as axis labels only, so I use no number from a figure.

## Summary

**Claim.** A prediction market's price is a forecast. On average, prices have been accurate: as good as or better than polls, surveys of forecasters and experts. Their known biases are a long-shot bias and some lag on thin markets. Manipulation has done little lasting harm so far.

**Method.** A survey, with some new data.

- **Three contract types** (Table 1), with the price that each reveals:
  - **winner-takes-all:** pays $1 if an event happens. "The price on a winner-take-all market represents the market’s expectation of the probability that an event will occur (assuming risk neutrality)."
  - **index:** pays $1 for each point of an outcome, such as a candidate's vote share. Its price is the market's mean.
  - **spread:** costs $1 and pays $2 if the outcome is above a line that traders set. The line is the market's median.
- **The markets reviewed** (Table 2): the Iowa Electronic Markets, with positions capped at $500, TradeSports, the Hollywood Stock Exchange and NewsFutures, which used play money. The largest was the Economic Derivatives market of Goldman Sachs and Deutsche Bank, with turnover in the "Hundreds of millions of dollars".
- **New comparisons:**
  - the Economic Derivatives market against the survey consensus, on 16, 12 and 11 data releases (Table 3).
  - TradeSports's S&P 500 range contracts against prices implied by CME options, on 23 July 2003 (Table 4).

**Findings, as the source reports them.**

| Setting | Measure | Number |
| --- | --- | --- |
| Iowa, four elections 1988–2000, the week before | average absolute error in vote share | about 1½ points, against 2.1 for the final Gallup poll |
| Table 3, payrolls / retail sales / ISM | mean absolute error, the consensus | 71.1 / 0.45 / 1.10 |
| The same | mean absolute error, the market | 72.2 / 0.46 / 1.07 |
| The same | correlation of the market with the outcome | 0.22 / 0.73 / 0.91 |
| The same | releases | 16 / 12 / 11 |
| Table 4, TradeSports, S&P 500 under 600 at the end of 2003 | bid / ask / implied by CME options, per $100 | 5 / 8 / 1 |
| The same, 1000 to 1099 | bid / ask / implied | 28 / 33 / 33.3 |
| Real against play money, NFL 2003 | accuracy | "approximately equally accurate" |

For Table 3 the authors conclude: "There are no statistically (or economically) meaningful differences in forecast performance". Table 4 shows that "the extremely unlikely (high and low) outcomes for the S&P 500 are relatively over-priced on Tradesports." This is "consistent with the longshot bias being more pronounced on smaller-scale exchanges."

## Where the claims go beyond the evidence

**Small samples, no tests.** The Iowa comparison covers four elections. Table 3 covers 11 to 16 releases. The authors state that "this early sample is sufficiently small that precise conclusions are difficult to draw". They report no test statistic for the claim of no difference.

**A price is a probability only under risk neutrality.** The authors set the problem aside: "we leave this issue aside and use the term probability to refer to risk-neutral probability." That is reasonable for small stakes, but not for a contract that pays when everyone is poor, such as a recession.

**The comparisons are against weak baselines.** The authors state that "comparing the performance of markets with a mechanistic application of poll-based forecasting may not provide a particularly compelling comparison." A poll is not a forecast of the result, so a market that beats a raw poll beats a straw man.

**The paper judges manipulation from a few cases.** Known attempts had little lasting effect: none "had much of a discernible effect on prices, except during a short transition phase." The cases are few, and the markets were small. The authors note that manipulation "depends – at least in part – on how thin the markets are". The incentive to manipulate also rises when decisions rest on the price.

**The markets are not today's.** The paper's evidence comes from markets of 2004, and the Policy Analysis Market never opened. Kalshi and Polymarket are larger, have different fees and rules, and list thousands of contracts, many thinly traded. The paper's evidence on accuracy and bias may not carry over.

## Use in this repo

**Which contract, and how to read its price (point 1).** Kalshi and Polymarket mostly list winner-takes-all contracts: yes or no on an event. So a prediction-market unit here would trade the first type, and its price is a risk-neutral probability. Two cautions for a strategy that reads it:

- **The spread matters.** A contract's bid and ask can be far apart on a thin market, as Table 4's spreads of 3 to 5 points per $100 show. The mid is the estimate, and a trade pays half the spread. `kalshi-makers-takers.md` gives Kalshi's fees and the cost gap between a maker and a taker. `costs.py` already has Polymarket's fees.
- **A family of contracts gives a distribution.** Kalshi lists ranges, like Table 4's S&P ranges. Their prices should sum to about 1. A family that sums above 1 shows the over-round, which a strategy must remove before it reads probabilities (`favourite-longshot-bias.md`).

**Biases that could be an edge (point 2):**

- **The long-shot bias:** Table 4's tails are overpriced against options, which is an edge for a seller of long shots. `favourite-longshot-bias.md` (Snowberg and Wolfers, 2010) explains it as misperception of small probabilities. `prediction-market-calibration.md` (Page and Clemen) finds the bias larger far from resolution.
- **Lag on thin markets:** the Saddam contract "responded to news about Iraq with a slight lag relative to deeper financial markets." A strategy could read a deeper market's move and trade the thin one. Testing it needs point-in-time history from both markets (#540).
- **Not an edge:** arbitrage between exchanges was "virtually absent" in the paper's data.

**What has changed since 2004 (point 3).** The paper's markets were small, and some used play money. Kalshi is regulated in the US, and Polymarket runs on a blockchain. Both list far more contracts. Three things a strategy here must check, which the paper couldn't:

- **Point-in-time history:** the bids, asks and trades as they were at each moment, from #540's sources. A settled contract's final price says nothing about the price a strategy would have seen.
- **Survivorship:** contracts that were listed and delisted, or that resolved in an unclear way. The paper's advice holds: "contracts must be clear, easily understood, and easily adjudicated."
- **Manipulation on thin contracts:** a strategy that trades on thin markets is the one that manipulation would hurt.

**Scoring (#109).** A prediction-market strategy states a probability, so it is judged by a proper scoring rule against the market's own price (`proper-scoring-rules.md`). The paper's Table 3 is the model: compare errors on the same events. But 11 to 16 events can't separate two forecasters, so the repo's comparisons need hundreds of resolved contracts.

**Compared with the other reviews (point 4).**

- **Page and Clemen (`prediction-market-calibration.md`):** they measure calibration directly, and find the long-shot bias that this survey sees only in Table 4.
- **Le (`crowd-wisdom-calibration.md`):** calibration by domain, horizon and trade size, on modern markets. That is the evidence that the paper says it lacks.
- **Snowberg and Wolfers (`favourite-longshot-bias.md`):** Wolfers's later paper, which explains the bias.

**Trials to count (#7).** These choices count as trials in the ledger:

- the contract type and family.
- how far before resolution the strategy trades.
- the cutoff for a long shot.
- the deeper market used as the lead.
