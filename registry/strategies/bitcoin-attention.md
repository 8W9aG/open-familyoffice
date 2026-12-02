# Bitcoin while attention runs high

Draw `draw-1202112326`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## The claim

When attention to bitcoin is abnormally high, its returns over the next weeks tend to be high. So at the start of each month, hold BTC-USD while the views of Wikipedia's Bitcoin article over the last 30 days run above their mean over the last year, and bills otherwise. The book earns a higher Sharpe ratio than holding BTC-USD throughout.

## The mechanism

New buyers come to bitcoin when they hear about it, and attention leads their buying. Rising attention brings a wave of new investors whose demand pushes the price up over the following weeks. Falling attention means fewer new buyers, and the price drifts. The ones who lose to the rule are the holders who stay in through the quiet spells, when the price lacks new demand.

## The sources

- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies* 34(6), 2689–2727. NBER working paper w24877. #1158 holds its review. Only its abstract and summaries were read: proxies for investor attention strongly forecast future cryptocurrency returns, and when crypto-specific attention is abnormally high, returns tend to rise. The summaries don't confirm which attention proxies the paper uses, so Wikipedia page views stand in for them here.
- The `wikipedia-pageviews` dataset (#964): daily views of English Wikipedia's Bitcoin article, from 2015-07-01, each day known a day after it ends. It is registered as an untradable ticker, `BTC-WIKI-VIEWS`, in this PR, so a rule can read it.

## The exact rule

- Ticker: BTC-USD.
- Horizon: monthly.
- Signal: hold while `mean(series(wikipedia-pageviews.Bitcoin, views), recent) > mean(series(wikipedia-pageviews.Bitcoin, views), year)`, with `recent: 30` and `year: 365` daily values.
- Sizing: the whole book in BTC-USD while the signal holds, else bills.
- Benchmark: the default, BTC-USD bought and held.

The windows are this thesis's choice, a month against a year, not tuned. The views start in mid-2015, so the rule trades from mid-2016.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above BTC-USD's, by stepping out of the long quiet declines, such as 2018 and 2022.

Refuted if the net Sharpe ratio is at or below BTC-USD's, or the deflated Sharpe ratio is below the harness's level. Attention also peaks at bubble tops, so the rule may buy the peaks, which would refute it.
