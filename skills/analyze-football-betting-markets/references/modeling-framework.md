# Modeling framework

## 1. Model roles

- Use Elo to estimate persistent strength, not the exact match script.
- Use Poisson to turn goal intensities into score, total, BTTS and handicap probabilities.
- Use scenario mixtures or Monte Carlo to represent lineup, tempo and game-state uncertainty.
- Use the de-vigged market as an information-rich comparator, not as an input that silently determines the answer.

## 2. De-vig the market

For decimal odds `o_i`:

`raw_i = 1 / o_i`

`no_vig_i = raw_i / sum(raw)`

Record the book, time and settlement rules. Do not compare a 90-minute 1X2 probability with a to-qualify price.

Convert American odds before de-vigging:

- positive `A`: `decimal = 1 + A / 100`
- negative `A`: `decimal = 1 + 100 / abs(A)`

When both 1X2 and a two-sided total are available, use `scripts/fit_market_lambdas.py` to estimate a market-implied Poisson baseline. Treat the fit as a description of market pricing, not an independent prediction.

## 3. Set goal intensities

Start from opponent-adjusted xG for and against. Regress small samples toward long-term strength. Adjust explicitly for:

- confirmed starters and role replacements;
- finishing/goalkeeping only when the evidence is persistent;
- tactical matchup and ability to solve a low block;
- transition outlets and set pieces;
- heat, rest and knockout tempo.

Weight process data above raw recent goals. Avoid double-counting an injury in both Elo and lambda adjustments.

## 4. Poisson layer

For team intensity `lambda`, the probability of `k` goals is:

`P(k) = exp(-lambda) * lambda^k / k!`

Build the joint score matrix and derive:

- 1X2 by comparing home and away goals;
- Under 2.5 from cells with total goals at most 2;
- BTTS No from cells where either team scores zero;
- exact scores from individual cells;
- DNB fair odds: `(1 - draw_probability) / win_probability`;
- Asian +1 fair odds: `1 + lose_probability / win_probability`, with one-goal defeat treated as push;
- qualification: `P(win90) + P(draw90) * P(advance | draw90)`.

Use a separate first-half intensity model for HT/FT. Do not infer HT/FT probability by multiplying independent half-time and full-time prices.

## 5. Sensitivity and scenario mixture

Run at least a plausible low/base/high intensity grid. Useful scenarios include:

- compact first half with delayed favorite breakthrough;
- favorite scores early and forces an open match;
- weak side scores first;
- weak-side outlet failure and territorial collapse;
- penalty or red card.

Report probability ranges when the preferred bet changes across scenarios. A single exact output is false precision when plausible lambdas differ materially.

For a no-document start, construct three lambda sets:

1. market-implied baseline from current odds;
2. independent process baseline from team and opponent data;
3. lineup/tactical downside and upside scenarios.

Explain why the independent baseline differs from the market before calling the difference an edge.

## 6. Calibration discipline

Large disagreement between models is information. If one model gives the favorite 52% and another 62%, expose the assumptions instead of averaging them mechanically.

Use these checks:

- Does the model reproduce the no-vig 1X2 distribution within an explainable distance?
- Are totals consistent with the sum of lambdas?
- Are exact-score probabilities consistent with the reported 1X2 and total probabilities?
- Does the claimed BTTS probability match the same lambdas?
- Are draw and qualification probabilities kept distinct?
- Are market edges larger than model uncertainty and bookmaker margin?

After the match, score both outcome calibration and process calibration. A 2-0 prediction can land while pre-match intensities are badly wrong if realized xG is 3.7 to 0.1.

## 7. Price thresholds

`fair_decimal = 1 / model_probability` for win/lose markets.

`EV = model_probability * offered_decimal - 1` for a no-push market.

Demand an uncertainty buffer. As a default, pass on small edges below roughly 3 percentage points unless the model and data are unusually stable. Never invent EV when only one side of a derivative market is available.

## 8. Script usage

Example:

```powershell
python scripts/football_poisson.py --home-name France --away-name Morocco --lambda-home 1.73 --lambda-away 0.70 --odds-1x2 1.61 4.00 6.50 --sensitivity-home 0.15 --sensitivity-away 0.10
```

Use the bundled Python runtime if `python` is not on `PATH`.

Fit a market baseline first when only odds are available:

```powershell
python scripts/fit_market_lambdas.py --home-name France --away-name Morocco --odds-format american --odds-1x2 -164 300 590 --odds-total -104 -106
```
