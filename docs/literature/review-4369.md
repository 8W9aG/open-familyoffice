# The Alpha Illusion — Reported Alpha from LLM Trading Agents Should Not Be Treated as Deployment Evidence

## Citation

Yuxuan Ye, Jun Han, Ao Hu, Juncheng Bu, Yiyi Chen, Liangjian Wen, Danilo Mandic, Danny Dongning Sun, Xu Yinghui and Zenglin Xu. Fudan, Shanghai University of Finance and Economics, Southwest University of Finance and Economics, Northeastern, Imperial and Peng Cheng Laboratory. [Audit code](https://github.com/hj1650782738/Trading). Preprint, [arXiv 2605.16895v1](https://arxiv.org/pdf/2605.16895v1), 16 May 2026. [The Alpha Illusion — Reported Alpha from LLM Trading Agents Should Not Be Treated as Deployment Evidence](https://arxiv.org/abs/2605.16895v1).

## Status

**planned**. #5055 will audit model return claims under matched controls.

## Read

On 2026-12-31, AI read the abstract and selected PDF text on the position argument, reporting protocol and reproduction appendix. It did not rerun the study or inspect every figure.

## Summary

The authors propose different reporting requirements for extraction, historical returns and deployment. They reproduce TradingAgents and QuantAgent for one year across five stocks. They compare each system with buy and hold before and after modeled trading frictions.

| Setting | Finding |
| --- | --- |
| TradingAgents | Sharpe falls from 0.43 to 0.22. Ending wealth falls from $106,400 to $102,300 |
| QuantAgent | Sharpe falls from −0.96 to −1.15. Ending wealth falls from $81,400 to $77,900 |
| Buy and hold | Ending wealth of $104,800 |

## Where the claims go beyond the evidence

**The demonstration covers three checks.** It addresses timing, universe selection and costs. It cannot establish the value of the other checks across architectures. Both named systems choose trades through model calls. The study provides no universal deterministic entry rule.

**Short histories limit inference.** A five-stock reproduction cannot resolve performance across independent market regimes. The authors present the protocol as a minimum screen.

## Use in this repo

**P1 and P2 cover inputs.** `open_familyoffice/evaluation/verdict.py` checks for look-ahead and `docs/soundness.md` describes the checks. Also preserve model cutoffs, retrieval timestamps, universe membership, suspensions and exits.

**P3 and P4 cover decisions.** Reverse the evidence and record direction, size and confidence changes. Compare confidence with later outcomes using `open_familyoffice/evaluation/stats/scoring.py`. A Brier score needs an explicit forecast.

**P5 and P6 cover implementation.** Add inference delay and token charges to the trading costs in `open_familyoffice/costs/`. Compare each agent alone with the ensemble under identical inputs. Preserve numerical calculations outside the prompts. These diagnostics belong in #5055 before any protocol change.
