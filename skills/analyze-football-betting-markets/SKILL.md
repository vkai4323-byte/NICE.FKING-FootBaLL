---
name: analyze-football-betting-markets
description: Autonomously research and analyze association-football (soccer) matches and betting markets even when the user supplies only a fixture. Browse current sources, build Elo/Poisson/market-implied/scenario models, de-vig odds, identify popular narratives, generate and price non-mainline and true contrarian bets, construct correlation-aware betting plans, and perform post-match calibration. Use for pre-match betting analysis, current price thresholds, evaluation of an existing slip, live-trigger planning, or post-match review.
---

# Analyze Football Betting Markets

Treat every recommendation as a price-dependent probability claim. Separate match prediction, market value, and portfolio construction.

## Core rules

- Verify the fixture, competition stage, kickoff time, settlement period, confirmed lineup, injuries, weather, referee, and current odds before modeling.
- When the user supplies no research, perform the full research workflow autonomously. Ask only when the fixture itself is ambiguous or access to the user's exact book is essential.
- Browse for current information unless the user explicitly forbids it. Do not reuse stale team news or odds from memory.
- Distinguish 90-minute markets from qualification, extra-time, and penalty-shootout markets.
- Prefer primary sources for schedules and lineups; use reputable statistics providers for xG and event data; timestamp every odds snapshot.
- Never infer value from a likely outcome alone. State model probability, fair odds, offered odds, uncertainty, and a pass threshold.
- Keep result bets, total-goal bets, and derivative bets in separate correlation clusters.
- Do not present betting as certain or encourage chasing losses. Use only risk capital and respect applicable laws and age limits.

## Workflow

### 1. Frame the task

Record the user's objective, fixture, available documents, existing bets, bankroll unit if supplied, and whether the request is pre-match, live, or post-match. If only team names are supplied, identify the most relevant scheduled fixture and state the assumption. Resolve ambiguous settlement rules before comparing markets.

### 2. Research the match autonomously

Read [research-playbook.md](references/research-playbook.md) and collect the minimum evidence pack. Search official competition information, team news, opponent-adjusted process statistics, likely or confirmed lineups, weather/referee context, current odds from multiple sources, and public-market narrative.

If a data class is unavailable, say so and reduce model confidence. Never invent current odds, injuries, xG or betting splits.

### 3. Build an evidence table

Collect and label:

- long-term strength: Elo, rankings, opponent-adjusted performance;
- recent process: xG, shots, shots on target, box entries, set pieces, pressing and transition data;
- lineup effects: role lost, replacement quality, formation, minutes restriction, bench depth;
- context: knockout incentives, rest, travel, weather and referee;
- market: opening/current/closing 1X2, totals, BTTS, handicap and relevant derivatives.

Separate facts, estimates, and assumptions. Do not treat possession as attacking presence or raw goals as stable finishing ability.

### 4. Map and invert the market narrative

Read [market-structure.md](references/market-structure.md). Write the market story in one sentence, then classify every candidate as:

1. popular mainline;
2. refined mainline;
3. non-mainline mechanism bet;
4. true anti-mainline bet.

Classify the side, total, timing and structural-presence narratives independently. Write the assumptions required for the popular story, then invert one assumption at a time to generate candidate anti-market bets. A favorite team total over can be mainline on team strength but anti-mainline on a low-total narrative.

### 5. Build a model ensemble

Read [modeling-framework.md](references/modeling-framework.md). Use at least:

- de-vigged market probabilities as a baseline, never as ground truth;
- an Elo or equivalent long-term strength prior;
- a Poisson score model with lineup- and opponent-adjusted goal intensities;
- scenario sensitivity for slow start, early goal, weak-side first goal, red card, and replacement-lineup failure.

When current 1X2 and total odds are available, run `scripts/fit_market_lambdas.py` to recover a transparent market-implied scoring baseline. Then run `scripts/football_poisson.py` with independently adjusted lambdas for score probabilities and fair prices. Report ranges when assumptions materially move the answer. Do not average incompatible model outputs without explaining weights.

### 6. Add the structural-presence gate

Before recommending weak-side corners, shots, goals, +0.5, draw, or qualification, test whether the weak side retains:

- a usable outlet or striker;
- a ball-progressor and final-third connector;
- width or set-piece delivery;
- enough defensive exits to avoid permanent pressure;
- substitutions that preserve the mechanism.

If the chain breaks, reduce both weak-side goal intensity and derivative-volume expectations. An attacking absence can damage the team's floor as well as its ceiling.

### 7. Price and construct the card

For every selection show:

- market and settlement period;
- model probability or win/push/lose probabilities;
- fair odds and minimum acceptable odds;
- narrative class and mechanism;
- correlated bets already present;
- main failure mode and live trigger.

Offer a ranked card, not a long unfiltered menu. Separate:

- best expected-value bet;
- best mainline refinement;
- strongest evidence-backed anti-market bet;
- small high-variance anti-market alternative;
- markets to avoid.

Use one primary expression per thesis. Mark no-bet when the price does not clear uncertainty and margin. Never recommend a bet merely because it is contrarian.

### 8. Review an existing slip

Group wagers by shared script rather than counting tickets. Identify duplicated exposure, accidental hedges, gaps, and whether a high-odds bet is genuinely contrarian or merely a refined version of the popular narrative.

### 9. Perform the post-match review

Read [post-match-review.md](references/post-match-review.md). Evaluate separately:

- financial result;
- predicted score path;
- causal process and event data;
- model calibration and price quality;
- portfolio construction;
- reusable rule changes.

Do not let a winning exact score validate incorrect process assumptions. Compare pre-match lambdas with realized xG, chance volume, lineup roles, and game state.

## Output structure

Lead with the decision. Then provide:

1. match and market state;
2. concise research log with timestamps and linked sources;
3. one-sentence popular narrative and its hidden assumptions;
4. model probability and fair-price table;
5. mainline, refined-mainline, non-mainline, and anti-mainline choices;
6. best-EV card versus most-contrarian card, with price thresholds and correlation notes;
7. live triggers or post-match calibration;
8. concise risk statement and data limitations.
