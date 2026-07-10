# Post-match review and calibration

## Review sequence

1. Confirm final score, halftime score, goal timeline, cards, penalties and settlement rules.
2. Calculate stake, return, net profit and ROI for each ticket.
3. Compare predicted and realized score path.
4. Compare pre-match lambdas with xG, shots, shots on target, box entries and territory.
5. Attribute errors to data, lineup interpretation, tactical assumption, model specification, price or variance.
6. Write reusable rule changes without overfitting one match.

## Result versus process matrix

| Outcome | Process | Interpretation |
|---|---|---|
| Right | Right | Strong evidence, still check price |
| Right | Wrong | Profitable variance; do not validate the causal model |
| Wrong | Right | Possible bad luck or price loss; review calibration |
| Wrong | Wrong | Revise data, assumptions or expression |

## France 2-0 Morocco calibration case

On 9 July 2026, France beat Morocco 2-0 after a 0-0 first half. Mbappe had a penalty saved in the 28th minute, scored in the 60th, and assisted Dembele in the 66th. FotMob/Opta reported approximately 3.69-0.14 xG, 22-5 shots and 28-8 opposition-box touches; possession was 48%-52%.

Sources:

- https://www.the-afc.com/en/national/fifa_world_cup.html/news/q-final-france-2-0-morocco
- https://www.fotmob.com/en-GB/matches/winner-ef-1-vs-canadamorocco/268s44l3s
- https://www.lemonde.fr/en/sports/article/2026/07/10/france-s-powerful-attack-secures-win-against-morocco-and-world-cup-semi-final-spot_6755328_9.html

### What the low-score model got right

- France won and kept a clean sheet.
- Under 2.5 and BTTS No landed.
- 2-0 was inside the highest-probability score cluster.
- HT draw/FT France landed.

### What it did not prove

- The match was not balanced: the chance-quality gap was extreme.
- The 0-0 halftime score did not mean Morocco controlled the first half; France had already won a penalty.
- Under landing did not validate weak-side survival, +1 or qualification bets.
- A correct exact score did not validate pre-match lambdas if the realized process was closer to territorial collapse.

### What the high-total model got right and wrong

- It correctly emphasized France's ability to generate repeated high-quality chances and attacking depth.
- Over 2.5 and France/France failed.
- Raw tournament goals were too noisy to justify a heavy Over recommendation without a scenario and price buffer.

### Slip settlement from the supplied screenshot

Assuming decimal odds and the displayed stakes:

| Bet | Stake | Odds | Result | Return |
|---|---:|---:|---|---:|
| Morocco DNB | 1.20 | 4.60 | Lost | 0.00 |
| France 2-0 | 1.00 | 6.75 | Won | 6.75 |
| France 1-0 | 1.00 | 6.30 | Lost | 0.00 |
| HT draw/FT France | 2.00 | 4.00 | Won | 8.00 |
| Total | 5.20 | | | 14.75 |

Net profit was 9.55 and ROI about 183.7%, before fees or special settlement rules.

### Reusable updates

- Split low score from close match. A match can finish 2-0 with a very large process gap.
- Add a weak-side structural-presence gate before recommending corners, shots, +0.5 or qualification.
- Treat a missing striker or vertical runner as a possible floor collapse, not only a ceiling reduction.
- Give extra weight to a favorite's ability to solve a low block through multiple creators and bench depth.
- Do not use possession as a proxy for threat.
- Grade a winning score-path ticket by whether the pre-match causal story survived event-data review.

## Generic review output

End every review with:

- profitable decisions worth repeating;
- profitable decisions caused mainly by variance;
- losing decisions whose process and price were still defensible;
- assumptions to remove or reweight;
- one or two concrete changes for the next match.
