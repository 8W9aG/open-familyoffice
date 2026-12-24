# Emotions in the news: the definitions

The market-psychology paper (#812) asks which emotions the news brings out for each ticker. This file fixes what each emotion means and how it is measured. It was written on 2026-12-01, before any return was read (#965). A later change to a definition is a new trial in the ledger (#7), not an edit that keeps the old name.

## The measure

GDELT's Global Knowledge Graph scores each article with word counts from many dictionaries (GCAM). The `gdelt` dataset keeps 16 of those dimensions for each ticker that an article names (#963). Each emotion below is the sum of the dimensions listed for it.

An emotion's score for a ticker on a day is its words per 1,000 words, in the articles that mention the ticker that day. The words are summed over the day's 15-minute batches before the division. A day with no mention has no score. It isn't zero, since no news is not calm news. A day's score is known at the start of the next UTC day.

`open_familyoffice/data/macro/emotions.py` holds the same map as code, and a test checks that the two agree.

## The emotions

The eight are those of Mohammad and Turney's NRC lexicon (#925), as #812's design chose. GCAM has no NRC lexicon, so each comes from the dimensions that #963 keeps, by name. The example words show what each emotion covers. They are examples, not the dictionaries' lists.

### Anger

Hostility towards a person, a firm or an event: a sense of being wronged.

- **Dimensions:** `wna anger` (WordNet Affect 1.1) and `liwc anger` (LIWC).
- **Examples:** angry, outrage, furious, hostile, resent, fury, rage, irritate, indignant, bitter.

### Anticipation

Looking forward to an event, with expectation rather than fear. #812's hope is anticipation with trust. Trust has no measure here, so hope is anticipation alone.

- **Dimensions:** `wna anticipation`.
- **Examples:** expect, await, anticipate, eager, hope, look forward, foresee, prospect, upcoming, intend.

### Disgust

Revulsion at conduct or a thing: something seen as corrupt or offensive.

- **Dimensions:** `wna disgust`.
- **Examples:** disgust, revolting, repugnant, sickening, nauseating, distaste, loathe, vile, abhor, repellent.

### Fear

Expectation of harm or loss. #812's fear.

- **Dimensions:** `wna negative-fear`, `wna panic` and `liwc anxiety`.
- **Examples:** fear, afraid, panic, worry, anxious, scared, alarm, dread, nervous, threat.

### Joy

Pleasure at an outcome. #812's greed or euphoria is joy with anticipation, both read at once.

- **Dimensions:** `wna joy`.
- **Examples:** joy, delight, happy, cheer, elated, glad, thrilled, jubilant, pleased, euphoria.

### Sadness

Loss or disappointment after an event. #812's regret.

- **Dimensions:** `wna sadness` and `liwc sadness`.
- **Examples:** sad, grief, sorrow, regret, gloomy, despair, mourn, disappointed, unhappy, dismal.

### Surprise

An event that wasn't expected, good or bad.

- **Dimensions:** `wna surprise`.
- **Examples:** surprise, astonish, unexpected, shock, stunned, startle, amazed, sudden, abrupt, jolt.

### Trust

Confidence in a person or a firm. GCAM keeps no trust dimension in the three dictionaries that #963 chose, so **trust is not measured**. The paper says so, and drops it.

## What isn't an emotion here

`gdelt` also keeps Loughran and McDonald's financial tone: negative, positive and uncertainty. Those words are a firm's financial language, not an emotion, so no emotion above counts them. A strategy may read them as tone.

`mentions` counts the articles that name the ticker. Attention with no emotion, such as #812's boredom, is read from mentions and page views (#964), not from these words.

## The hypotheses (#966)

These were written on 2026-12-02, before the back-fill read any history, and before any return was read. Each one is a strategy with a sign. It goes in the trial ledger (#7) before it runs. A change to one is a new trial.

**The signal.** A ticker's emotion *jumps* on a day when its score is more than two standard deviations above its mean. The mean and the deviation come from the ticker's previous 60 days with a mention, so each jump is known when it happens. A ticker needs 60 such days before it can jump.

**The trade.** The strategy buys the ticker at the first close after the day's score is known. It holds the ticker for the horizon, against SPY, with equal weights across the tickers held. The score is the return over SPY, after the harness's costs.

**The horizons.** 5 and 21 trading days, a week and a month.

| Emotion | Sign of the return after a jump | Why |
| --- | --- | --- |
| Fear | Positive | The news overreacts to a threat, and the price comes back (#812's example) |
| Anger | Positive | The same overreaction, to a sense of being wronged |
| Disgust | Positive | The same overreaction, to conduct seen as offensive |
| Sadness | Positive | The same overreaction, to a loss |
| Joy | Negative | Euphoria pushes the price above value, and the price comes back |
| Anticipation | Negative | The expectation is in the price before the event |
| Surprise | Either | No sign is set, so the test is two-sided |

That makes 14 tests: seven emotions at two horizons. They are one family, so the verdict adjusts for all 14 at once, with the tickers pooled in each strategy. #812's paper reports each one, the failures included.
