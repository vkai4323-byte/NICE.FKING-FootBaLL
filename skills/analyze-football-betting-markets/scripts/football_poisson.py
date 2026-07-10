#!/usr/bin/env python3
"""Compute football score probabilities and fair prices from Poisson intensities."""

from __future__ import annotations

import argparse
import json
import math
from typing import Dict, Iterable, List, Tuple


def poisson_pmf(lam: float, goals: int) -> float:
    return math.exp(-lam) * (lam**goals) / math.factorial(goals)


def score_matrix(home_lambda: float, away_lambda: float, max_goals: int) -> List[List[float]]:
    home = [poisson_pmf(home_lambda, i) for i in range(max_goals + 1)]
    away = [poisson_pmf(away_lambda, j) for j in range(max_goals + 1)]
    matrix = [[home[i] * away[j] for j in range(max_goals + 1)] for i in range(max_goals + 1)]
    mass = sum(sum(row) for row in matrix)
    return [[cell / mass for cell in row] for row in matrix]


def fair(probability: float) -> float | None:
    return None if probability <= 0 else 1.0 / probability


def summarize(home_lambda: float, away_lambda: float, max_goals: int, draw_advance_home: float) -> Dict[str, object]:
    matrix = score_matrix(home_lambda, away_lambda, max_goals)
    home_win = draw = away_win = 0.0
    under_15 = under_25 = under_35 = btts_yes = 0.0
    away_plus_one_win = away_plus_one_push = away_plus_one_lose = 0.0
    scores: List[Tuple[float, int, int]] = []

    for home_goals, row in enumerate(matrix):
        for away_goals, probability in enumerate(row):
            scores.append((probability, home_goals, away_goals))
            if home_goals > away_goals:
                home_win += probability
            elif home_goals == away_goals:
                draw += probability
            else:
                away_win += probability

            total = home_goals + away_goals
            under_15 += probability if total <= 1 else 0.0
            under_25 += probability if total <= 2 else 0.0
            under_35 += probability if total <= 3 else 0.0
            btts_yes += probability if home_goals > 0 and away_goals > 0 else 0.0

            if away_goals >= home_goals:
                away_plus_one_win += probability
            elif home_goals == away_goals + 1:
                away_plus_one_push += probability
            else:
                away_plus_one_lose += probability

    scores.sort(reverse=True)
    away_plus_one_fair = None
    if away_plus_one_win > 0:
        away_plus_one_fair = 1.0 + away_plus_one_lose / away_plus_one_win

    home_qualify = home_win + draw * draw_advance_home
    away_qualify = away_win + draw * (1.0 - draw_advance_home)

    return {
        "lambdas": {"home": home_lambda, "away": away_lambda, "total": home_lambda + away_lambda},
        "1x2": {"home": home_win, "draw": draw, "away": away_win},
        "fair_odds_1x2": {"home": fair(home_win), "draw": fair(draw), "away": fair(away_win)},
        "totals": {
            "under_1_5": under_15,
            "over_1_5": 1.0 - under_15,
            "under_2_5": under_25,
            "over_2_5": 1.0 - under_25,
            "under_3_5": under_35,
            "over_3_5": 1.0 - under_35,
        },
        "btts": {"yes": btts_yes, "no": 1.0 - btts_yes},
        "dnb_fair_odds": {
            "home": (1.0 - draw) / home_win if home_win > 0 else None,
            "away": (1.0 - draw) / away_win if away_win > 0 else None,
        },
        "qualification": {"home": home_qualify, "away": away_qualify},
        "away_plus_1": {
            "win": away_plus_one_win,
            "push": away_plus_one_push,
            "lose": away_plus_one_lose,
            "fair_decimal": away_plus_one_fair,
        },
        "top_scores": [
            {"home_goals": h, "away_goals": a, "probability": p, "fair_decimal": fair(p)}
            for p, h, a in scores
        ],
    }


def de_vig(odds: Iterable[float]) -> List[float]:
    raw = [1.0 / odd for odd in odds]
    total = sum(raw)
    return [value / total for value in raw]


def american_to_decimal(odd: float) -> float:
    if odd == 0:
        raise ValueError("American odds cannot be zero.")
    return 1.0 + odd / 100.0 if odd > 0 else 1.0 + 100.0 / abs(odd)


def metric_ranges(
    base_home: float,
    base_away: float,
    delta_home: float,
    delta_away: float,
    max_goals: int,
    draw_advance_home: float,
) -> Dict[str, Dict[str, float]]:
    cases = []
    for home_lambda in sorted({max(0.01, base_home - delta_home), base_home, base_home + delta_home}):
        for away_lambda in sorted({max(0.01, base_away - delta_away), base_away, base_away + delta_away}):
            cases.append(summarize(home_lambda, away_lambda, max_goals, draw_advance_home))

    paths = {
        "home_win": lambda x: x["1x2"]["home"],
        "draw": lambda x: x["1x2"]["draw"],
        "away_win": lambda x: x["1x2"]["away"],
        "under_2_5": lambda x: x["totals"]["under_2_5"],
        "btts_no": lambda x: x["btts"]["no"],
        "away_qualify": lambda x: x["qualification"]["away"],
    }
    return {
        name: {"min": min(getter(case) for case in cases), "max": max(getter(case) for case in cases)}
        for name, getter in paths.items()
    }


def pct(value: float) -> str:
    return f"{100.0 * value:.1f}%"


def dec(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.2f}"


def markdown(result: Dict[str, object], home_name: str, away_name: str, top_n: int) -> str:
    one_x_two = result["1x2"]
    fair_1x2 = result["fair_odds_1x2"]
    totals = result["totals"]
    btts = result["btts"]
    lines = [
        f"# {home_name} vs {away_name}",
        "",
        "| Market | Probability | Fair decimal |",
        "|---|---:|---:|",
        f"| {home_name} 90-min win | {pct(one_x_two['home'])} | {dec(fair_1x2['home'])} |",
        f"| Draw | {pct(one_x_two['draw'])} | {dec(fair_1x2['draw'])} |",
        f"| {away_name} 90-min win | {pct(one_x_two['away'])} | {dec(fair_1x2['away'])} |",
        f"| Under 2.5 | {pct(totals['under_2_5'])} | {dec(fair(totals['under_2_5']))} |",
        f"| BTTS No | {pct(btts['no'])} | {dec(fair(btts['no']))} |",
        "",
        "## Top scores",
        "",
        "| Score | Probability | Fair decimal |",
        "|---|---:|---:|",
    ]
    for score in result["top_scores"][:top_n]:
        lines.append(
            f"| {score['home_goals']}-{score['away_goals']} | {pct(score['probability'])} | {dec(score['fair_decimal'])} |"
        )
    if "market" in result:
        lines.extend(["", "## 1X2 market comparison", "", "| Outcome | No-vig market | Model | EV |", "|---|---:|---:|---:|"])
        for key, label in (("home", home_name), ("draw", "Draw"), ("away", away_name)):
            market = result["market"][key]
            lines.append(f"| {label} | {pct(market['no_vig'])} | {pct(one_x_two[key])} | {market['ev']:.1%} |")
    if "sensitivity" in result:
        lines.extend(["", "## Sensitivity ranges", "", "| Metric | Range |", "|---|---:|"])
        for name, bounds in result["sensitivity"].items():
            lines.append(f"| {name} | {pct(bounds['min'])} - {pct(bounds['max'])} |")
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home-name", default="Home")
    parser.add_argument("--away-name", default="Away")
    parser.add_argument("--lambda-home", type=float, required=True)
    parser.add_argument("--lambda-away", type=float, required=True)
    parser.add_argument("--max-goals", type=int, default=12)
    parser.add_argument("--draw-advance-home", type=float, default=0.5)
    parser.add_argument("--odds-1x2", nargs=3, type=float, metavar=("HOME", "DRAW", "AWAY"))
    parser.add_argument("--odds-format", choices=("decimal", "american"), default="decimal")
    parser.add_argument("--sensitivity-home", type=float, default=0.0)
    parser.add_argument("--sensitivity-away", type=float, default=0.0)
    parser.add_argument("--top-scores", type=int, default=8)
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.lambda_home <= 0 or args.lambda_away <= 0:
        raise SystemExit("Goal intensities must be positive.")
    if not 0 <= args.draw_advance_home <= 1:
        raise SystemExit("--draw-advance-home must be between 0 and 1.")
    if args.max_goals < 6:
        raise SystemExit("--max-goals must be at least 6.")

    result = summarize(args.lambda_home, args.lambda_away, args.max_goals, args.draw_advance_home)
    if args.odds_1x2:
        offered_odds = (
            [american_to_decimal(odd) for odd in args.odds_1x2]
            if args.odds_format == "american"
            else list(args.odds_1x2)
        )
        if any(odd <= 1 for odd in offered_odds):
            raise SystemExit("Decimal odds must be greater than 1.")
        no_vig = de_vig(offered_odds)
        result["market"] = {
            key: {"offered_decimal": odd, "no_vig": market_p, "ev": result["1x2"][key] * odd - 1.0}
            for key, odd, market_p in zip(("home", "draw", "away"), offered_odds, no_vig)
        }
    if args.sensitivity_home > 0 or args.sensitivity_away > 0:
        result["sensitivity"] = metric_ranges(
            args.lambda_home,
            args.lambda_away,
            args.sensitivity_home,
            args.sensitivity_away,
            args.max_goals,
            args.draw_advance_home,
        )

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(markdown(result, args.home_name, args.away_name, args.top_scores))


if __name__ == "__main__":
    main()
