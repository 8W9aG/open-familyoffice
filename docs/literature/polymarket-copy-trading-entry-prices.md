# Realistic Entry Prices Turn Apparent Polymarket Copy-Trading Profits into Losses

**Citation.** Silviu Burz (Georgia Institute of Technology and POLITEHNICA Bucharest), Costin-Gabriel Chiru, and Traian Rebedea (National University of Science and Technology POLITEHNICA Bucharest). "Realistic entry prices turn apparent Polymarket copy-trading profits into losses". *Finance Research Letters*, Volume 115, Article 111223, cover date January 2027, available online 17 December 2026 ([doi.org/10.1016/j.frl.2026.111223](https://doi.org/10.1016/j.frl.2026.111223), CC BY 4.0). Open-access sponsorship in Elsevier metadata is "GALILEO Consortium: Core Hybrid journals RAP 2025". Code, frozen data, and reference outputs sit on Zenodo ([doi.org/10.5281/zenodo.25319502](https://doi.org/10.5281/zenodo.25319502), version `frl-r1` at [doi.org/10.5281/zenodo.25319504](https://doi.org/10.5281/zenodo.25319504), GitHub tag `frl-r1`, commit `28a4c50`). The code uses MIT and the derived data use CC BY 4.0.

Two metadata points stand out. Issue #5109 names the third author "Traian Eugen Rebedea", while Crossref, Elsevier, and Zenodo list "Traian Rebedea". The paper went online on 17 December 2026, while the journal volume carries a January 2027 cover date. Funding details, conflict statements, and any AI-tool disclosures do not appear in API metadata or the Zenodo README.

**Status.** **Planned.** The paper strengthens #4125, which checks our trade-based contract fills against Polymarket order-book asks. It also motivates #5146, which adds UMA on-chain proposal times to `open_familyoffice/data/markets/polymarket.py` so `event_replay.py` can stop or flag post-proposal fills.

**Read.** Read on 1 January 2027 through a reader subagent. ScienceDirect returned HTTP 403 behind Cloudflare, so we did not read the published PDF or HTML prose. No arXiv or Europe PMC copy exists. We read verbatim: the abstract (Semantic Scholar API), bibliographic metadata (Crossref, OpenAlex, Elsevier XML), and the full Zenodo code archive (`polymarket-copy-trading-audit-frl-r1.zip`). From that archive we read `README.md`, `RESULTS_INDEX.md`, `DATA_DICTIONARY.md`, both license files, and eleven reference JSON files in `analysis/metrics_v2/`. Every number below comes from those verbatim files. We did not see the article's narrative prose, figures, received or accepted dates, or front-matter disclosures.

## Summary

**Claim.** Apparent Polymarket copy-trading profits come from unrealistic archived entry prices. When a delayed follower must pay at least the leader's fill price, the gains vanish and turn slightly negative. Buying from an archived order book gives the same loss. Most copied trades come from two wallets buying near-certain contracts after UMA proposes an outcome on-chain.

**Method.**

- **Universe.** 1,054 unique wallets from a Polymarket leaderboard snapshot on 2 May 2026 (40 PnL lists), less two exchange contracts. Complete event histories cover 1,049 wallets historically and 1,051 in Days 1 to 60. A non-leaderboard random pool holds 1,350 wallets for persistence checks and matched-pool contrasts.
- **Data.** Polymarket Data API v1 (with a v2 parity rerun), Gamma API, and CLOB price histories. Polygon RPC logs supply CTF `ConditionResolution` events, UMA `ProposePrice` events, and on-chain trade receipts. PMXT v2 hourly Parquet archives supply Level-2 order-book snapshots.
- **Ranking rule.** Each day at UTC cut-off, the rule ranks wallets on positions resolved before the cut-off. It uses Brier score over a 90-day lookback, requires at least 10 resolved positions, and selects the top 10 wallets. A midrange variant scores only positions priced from 0.15 to 0.85.
- **Copy rule.** The follower copies each selected leader's purchase at least 1 hour later (median 84.5 minutes, maximum 120 minutes). Each copy stakes USD 100, caps at one copy per leader, market, and side, and holds to binary settlement. The rule drops any fill price above 1.
- **Entry price models.** Four models run on the same copies, with no separate fee schedule:
  1. *Archived price plus 1 cent*: `m + 0.01`, where `m` is the first archived public price at or after the 1-hour delay.
  2. *Leader-price floor*: `max(m + 0.01, p_leader)`, added after data collection.
  3. *Conservative floor*: `max(m, p_leader) + 0.01`, dropping trades above 1.
  4. *Order-book ask VWAP*: the volume-weighted ask price to buy USD 100 from a PMXT book at most 30 minutes old (rule R1). Six other rules test R1 at the target delay and rules R2 to R6.
- **Windows.** Historical covers 1 January 2023 to 2 May 2026. The primary prospective window covers Days 1 to 60 (23 May 2026 to 21 July 2026). Extended windows cover Days 1 to 120, Days 1 to 150, and Days 61 to 150.
- **Inference and baselines.** 95% confidence intervals cluster by leader, with condition and entry-week checks. The study also runs 10,000-resample leader-cluster bootstraps and exact two-sided sign tests. Baselines include the leaders' own returns, the non-leaderboard random pool, split-half Brier persistence, and a 1,030-case sensitivity grid.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| Prospective Days 1 to 60 (1,470 trades, 15 leaders) | archived price + 1c mean (95% CI) | +20.53% (+10.55% to +30.50%) |
| Same | leaders' own return at `p_leader` (95% CI) | +6.89% (−3.21% to +16.98%) |
| Same | leader-price floor mean (95% CI) | −0.58% (−2.68% to +1.52%) |
| Same | conservative floor (714 priced) | −2.08% (−5.83% to +1.67%) |
| Same | trades with `m < p_leader`, floor active | 92.4%, 86.4% (median gap 9.0c) |
| Same, wallet concentration | top-1 share, top-2 share, effective leaders `G_HHI` | 46.05%, 90.41%, 2.43 |
| Same, dropping top 2 wallets (141 trades, 13 leaders) | archived + 1c, floor, leaders' own | +8.88%, −0.74%, +3.84% |
| Days 1 to 150 (3,246 trades, 19 leaders) | archived + 1c, floor (95% CI), top-2 share | +15.52%, −1.84% (−3.27% to −0.41%), 91.50% |
| Historical (3,807 trades, 95 leaders) | archived + 1c, floor (95% CI), leaders' own | −10.29%, −13.65% (−20.46% to −6.84%), −1.48% |
| Order book R1, Days 1 to 60 (1,470 trades) | no timely book, empty ask, thin, usable (USD 100) | 971, 354, 13, 132 |
| Usable books (132 trades) | archived + 1c, floor, USD 100 book ask VWAP | +7.09%, −6.62%, −7.18% |
| Same | book less floor (95% CI) | −0.56 pp (−2.56 to +1.44) |
| Other buyers' fills, 5-min window (38 of 1,338 trades) | archived + 1c, floor, other-buyer VWAP | +2.77%, −7.63%, −7.54% |
| UMA timing, Days 1 to 60 (1,470 trades) | proposed before entry, before leader buy | 1,314 (89.4%), 1,274 (86.7%) |
| Same, open with no proposal (148 trades, 80 usable books) | archived + 1c, floor, usable book VWAP | +11.12%, −1.28%, −4.06% |
| 1,030-case grid across all 4 windows | cases with 95% CI above zero: archived, floor | 201 of 1,030, 0 of 1,030 |
| Midrange Brier `[0.15, 0.85]`, Days 1 to 150 (2,902 trades) | archived + 1c, floor (95% CI) | +0.80%, −3.62% (−6.19% to −1.05%) |
| Reaction delay 1 min to 60 min, Days 1 to 60 | floor return across delays | −0.86% to −0.58% |
| Historical random-pool contrast (complete wallets) | raw diff, exact market-side diff (69 pairs) | +16.57 pp, −8.23 pp (−33.87 to +17.40) |
| Split-half Brier persistence (262 leaderboard wallets) | raw Spearman rho, midrange, residualized | 0.638, 0.280, 0.286 |

The appendix midpoint check explains why archived prices sit below leaders' fills. On 353 observed books with bids and no ask, `m` lies within 0.5 cents of `(best_bid + 1) / 2` in 331 cases. On 137 two-sided books, `m` lies within 0.5 cents of the midpoint in 122 cases. When a near-certain contract has no ask left, the archived price sits far below 1 and creates a phantom gain.

## Where the claims go beyond the evidence

**The leader-price floor came after seeing the data.** The authors state this in the abstract. That makes the primary −0.58% figure a post-hoc adjustment rather than a pre-specified test. The PMXT order-book check (−7.18% vs −6.62% on 132 trades) and other-buyers' fills (−7.54% vs −7.63% on 38 trades) give independent support. So the main conclusion holds despite the post-hoc rule.

**Pre-window freeze is not a third-party preregistration.** The archive's `policy_freeze_20260522.json` calls itself "timestamped pre-window project history, not third-party preregistration". It also notes that the code loaded 90 days of prehistory (`warmup_days: 0`) instead of applying a candidate-window blackout.

**Order-book coverage is sparse.** Only 132 of 1,470 prospective trades (9.0%) had a timely book offering USD 100. Archive outages left 357 trades uncaptured, 603 were stale, and 354 had no ask. The 132 usable books are enough to show that archived prices fail, not to price the full 1,470-trade ledger.

**Two wallets drive almost every prospective number.** Effective leader count `G_HHI` is 2.43 in Days 1 to 60 and 1.84 in Days 1 to 150. Leader-clustered intervals are thin at that concentration, and equal-leader intervals span −38.73% to +45.78%. The authors report this concentration openly. They also show the result holds without the top two wallets (−0.74% in Days 1 to 60, −7.96% in Days 1 to 150).

**No explicit Polymarket fee schedule.** The models charge either a 1-cent premium or book ask depth, not Polymarket's price-dependent taker fee. Adding fees would push the negative floored and book returns lower, so this omission only makes the negative conclusion conservative.

**No multiple-testing adjustment across the 1,030-case grid.** The grid reports nominal 95% confidence intervals without family-wise adjustment. Because 0 of 1,030 cases sit above zero under either floor rule, adjusting for multiple tests would not change the result.

**One venue and a short prospective window.** All tests run on Polymarket, and the primary prospective sample is 60 days (extended to 150 days). The authors' historical window (3.3 years) shows even larger losses (−13.65% floored).

## Use in this repo

**Our fill model avoids the archived-midpoint trap, with one residual gap.** `fill()` in `open_familyoffice/betting/contract_fills.py` never fills at an archived midpoint or last price. A taker order fills only at later trades where a taker bought the same side. Each fill takes up to that trade's size minus Polymarket's 8.5% on-chain revert haircut (`REVERT_HAIRCUT`), plus the venue's taker fee (`costs.VENUES`). When an ask book is empty, no later taker buy occurs and the replay records zero fills instead of a phantom gain. That is why `polymarket-btc-daily-wallet-copy-top` filled only 503 of 4,628 orders and lost 20.2% a year (Sharpe −0.38, DSR 0.010). One residual gap remains. Because `fill()` scans forward for a full step (1 hour or 1 day), a later price drop can beat the decision-time ask. A small outlying trade later in that window can do the same. Burz et al. show that book asks (−7.18%) and other-buyers' fills (−7.54%) track the floor. That strengthens #4125, which checks our trade-based fills against Polymarket Level-2 order-book asks.

**Our wallet-copy strategies do not need a new floor check, and our paper already tested the delay.** The harness already rejected all seven wallet-copy strategies (`polymarket-btc-daily-wallet-copy-top` and its variants, DSR at most 0.474). Our published study (`papers/polymarket-wallet-copy/README.md`, Table 2) already separated leader price (0.0% after fee) from next trade (+0.2%), 1 minute (−0.7%), and 1 hour (−7.0%). `polymarket-btc-daily-wallet-copy-top-discount` also tested entering only below the leaders' mean price, and the harness rejected it (Sharpe −0.019, DSR 0.006). Other Polymarket rules signal from a last trade price, such as `polymarket_btc_daily_final_hours_favourites.py`. Even there, `contract_fills.py` still requires later taker buys. Checking those fills against Level-2 asks in #4125 covers every Polymarket rule at once, without adding a leader-specific floor to non-copy rules.

**Our replay can still buy after a UMA outcome proposal on non-daily markets.** `open_familyoffice/data/markets/polymarket.py` sets `Contract.closes` to Gamma's scheduled `endDate` (`members()`) and records `PAYOUT` at UMA's final resolution (`resolved_at` in `edges()`). It does not record UMA's `ProposePrice` timestamp. For daily Bitcoin markets (`btc-up-or-down-daily`), the outcome is unknown until noon New York time (`endDate`). `polymarket_btc_daily_final_hours_favourites.py` also stops an hour before noon, so post-proposal buys cannot happen there. Early-deciding or open-ended markets differ, including monthly thresholds, Fed decisions, elections, and `tag:` series whose `endDate` follows the event. There UMA can propose an outcome before `endDate`, and `fill()` still allows fills up to `contract.closes`. The harness already rejected every current Polymarket favourite strategy, so no live or paper-trade rule faces this risk today. Issue #5146 tracks recording UMA proposal times and stopping or flagging post-proposal fills before any new Polymarket rule passes.

**Leader concentration belongs in copy-trading studies, not on the general `Replay` dataclass.** Burz et al. show that two wallets produced 90.41% of prospective trades (`G_HHI = 2.43`) and 20.19 of the 21.11 percentage-point price-rule gap. Neither `Replay` in `open_familyoffice/betting/event_replay.py` nor `scripts/wallet_copy_study.py` currently reports top-leader share or `G_HHI`. Most event-contract strategies do not follow wallets, so adding leader concentration to `Replay` would clutter unrelated records. Instead, any future copy-trading study or passing copy-trading strategy write-up should report top-1 share, top-2 share, `G_HHI`, and returns after dropping the top two leaders.

**Cross-references for open literature issues.** Comments on #2110 (Jia & Sun, 2026) and #3536 (Akey et al., 2026) link this review, since both papers evaluate Polymarket trader skill and copy-trading profitability.
