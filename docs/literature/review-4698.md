# AI Tidbits — Anthropic models and Google advertising

## Citation

Justin Post and Nitin Bansal, BofA Securities, [AI Tidbits, Anthropic launches new models and Google testing new AI ad formats](https://x.com/HexagoneMarkets/status/2136093889895231849), 23 December 2026.
STOCKFR shared the note on X on 24 December UTC.

## Status

**not applicable**. The pages provide neither a dated probability nor a repeatable test of advertising adoption.

## Read

On 31 December 2026, a model read the French post and both English pages through FxTwitter and optical character recognition.
The objectives come from the second page. We did not obtain the analyst models or advertising test results.

## Summary

The analysts expect better model performance at unchanged token prices to support usage.
They also consider whether conversational search can reveal buying intent and increase revenue per session.
They value Alphabet on earnings and Anthropic on sales.

| Setting | Source finding |
| --- | --- |
| Opus 5.6 input / output per million tokens | $4 / $20 |
| Sonnet 5.6 input / output per million tokens | $2 / $10 |
| Alphabet A / C reference prices | $289.92 / $286.02 |
| Alphabet objective | $380 at 24 times estimated 2027 core earnings plus net cash per share |
| Anthropic reference / objective | $137.85 / $148 at nine times estimated 2028 revenue |

## Where the claims go beyond the evidence

**Capability is an intermediate result.** A model benchmark cannot measure paid usage, customer retention or marginal profit.
The advertising format was a test. The note gives no control group, sample size or revenue lift.
Different valuation years also prevent a direct comparison of multiples.

## Use in this repo

**Avoid duplicate signals.** `registry/tickers/GOOGL.yaml` and `registry/tickers/GOOG.yaml` represent two claims on the same business.
Compare one class with a sector benchmark only after confirming the target horizon.
We found no matching ANT ticker file. The two objectives supply no probabilities for `open_familyoffice/evaluation/stats/scoring.py`.
Keep the narrative separate from the list overlap in #4682.
