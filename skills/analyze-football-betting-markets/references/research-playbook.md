# Autonomous research playbook

Use this playbook when the user provides only a fixture or incomplete material.

## 1. Identify the event

Confirm competition, stage, date, venue, kickoff timezone, home/away designation and settlement context. Prefer the competition organizer, federation or league. If multiple fixtures match, state which one is being analyzed.

## 2. Collect the minimum evidence pack

| Evidence | Minimum target | Preferred source |
|---|---|---|
| Fixture | Date, stage, venue | Competition organizer or federation |
| Strength | Elo/rating plus opponent quality | Reputable rating source |
| Process | Recent xG, shots, SOT, box entries, set pieces | Opta-powered provider, FBref, official data |
| Availability | Confirmed absences and likely replacements | Team/coach, official squad, Reuters/AP, strong local reporting |
| Tactics | Formation, build-up, pressing, transition outlets | Confirmed lineups and reputable tactical reporting |
| Context | Rest, travel, weather, referee, knockout rules | Official schedule and weather/referee sources |
| Market | Current 1X2, handicap, total, BTTS and key derivatives | Two or more books/exchanges when possible |
| Sentiment | Public picks, bet splits, headlines | Tracking pages and social sources, used only as sentiment |

Do not use tipster selections as factual evidence. Do not infer current form from head-to-head records alone.

## 3. Search in layers

Start with four query families and refine:

1. `TEAM A TEAM B date competition official`
2. `TEAM A TEAM B injuries lineup press conference`
3. `TEAM A TEAM B xG shots corners recent stats`
4. `TEAM A TEAM B odds moneyline handicap total BTTS`

Open direct supporting pages rather than relying on snippets. Cross-check material claims. For breaking lineup news, prefer a current official source over an older preview.

## 4. Timestamp the market

For every odds snapshot record:

- book or exchange;
- timestamp and timezone;
- decimal or American format;
- 90-minute versus qualification settlement;
- both sides of totals/handicaps where available.

Compare at least two sources when possible. Do not mix prices from different times into a synthetic market without labeling it.

## 5. Reconstruct the popular narrative

Use three signals:

- price: favorite strength, total and movement;
- commentary: dominant media and analyst framing;
- crowd: public betting splits or repeated selections.

Price is the strongest signal. Crowd data can be biased and should not override the market.

Write the narrative as assumptions, for example:

`Favorite wins` + `weak side creates little` + `match stays under 2.5` + `breakthrough comes late`.

This assumption list becomes the input to the inversion process in `market-structure.md`.

## 6. Handle missing data

- If exact current odds are unavailable, output fair odds and minimum thresholds instead of claiming EV.
- If xG is unavailable, use shots, SOT, big chances and opponent-adjusted scoring with wider uncertainty.
- If lineups are unconfirmed, model at least two lineup scenarios.
- If derivative data is unavailable, do not fabricate corners, cards or player-prop probabilities.
- If the market edge disappears across plausible scenarios, recommend no bet.
