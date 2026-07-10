#!/usr/bin/env python3
"""Fit a transparent Poisson scoring baseline to current 1X2 and O/U 2.5 odds."""

from __future__ import annotations

import argparse
import json
from typing import Iterable, List

from football_poisson import american_to_decimal, de_vig, summarize


def convert(values: Iterable[float], odds_format: str) -> List[float]:
    result = list(values)
    if odds_format == "american":
        return [american_to_decimal(value) for value in result]
    if any(value <= 1 for value in result):
        raise ValueError("Decimal odds must be greater than 1.")
    return result


def frange(start: float, stop: float, step: float):
    value = start
    while value <= stop + step / 2:
        yield round(value, 10)
        value += step


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--home-name", default="Home")
    parser.add_argument("--away-name", default="Away")
    parser.add_argument("--odds-format", choices=("decimal", "american"), default="decimal")
    parser.add_argument("--odds-1x2", nargs=3, type=float, required=True, metavar=("HOME", "DRAW", "AWAY"))
    parser.add_argument("--odds-total", nargs=2, type=float, required=True, metavar=("UNDER_2_5", "OVER_2_5"))
    parser.add_argument("--min-lambda", type=float, default=0.10)
    parser.add_argument("--max-lambda", type=float, default=3.50)
    parser.add_argument("--step", type=float, default=0.02)
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args()

    if args.step <= 0 or args.min_lambda <= 0 or args.max_lambda <= args.min_lambda:
        raise SystemExit("Invalid lambda search bounds.")

    odds_1x2 = convert(args.odds_1x2, args.odds_format)
    odds_total = convert(args.odds_total, args.odds_format)
    target_1x2 = de_vig(odds_1x2)
    target_total = de_vig(odds_total)
    target_under = target_total[0]

    best = None
    for home_lambda in frange(args.min_lambda, args.max_lambda, args.step):
        for away_lambda in frange(args.min_lambda, args.max_lambda, args.step):
            model = summarize(home_lambda, away_lambda, 10, 0.5)
            probs = model["1x2"]
            error = (
                (probs["home"] - target_1x2[0]) ** 2
                + (probs["draw"] - target_1x2[1]) ** 2
                + (probs["away"] - target_1x2[2]) ** 2
                + (model["totals"]["under_2_5"] - target_under) ** 2
            )
            if best is None or error < best["error"]:
                best = {"error": error, "model": model}

    assert best is not None
    output = {
        "teams": {"home": args.home_name, "away": args.away_name},
        "market_no_vig": {
            "home": target_1x2[0],
            "draw": target_1x2[1],
            "away": target_1x2[2],
            "under_2_5": target_under,
        },
        "fitted_lambdas": best["model"]["lambdas"],
        "fitted_probabilities": {
            **best["model"]["1x2"],
            "under_2_5": best["model"]["totals"]["under_2_5"],
            "btts_no": best["model"]["btts"]["no"],
        },
        "squared_error": best["error"],
    }

    if args.format == "json":
        print(json.dumps(output, ensure_ascii=False, indent=2))
        return

    def pct(value: float) -> str:
        return f"{value * 100:.1f}%"

    print(f"# Market-implied baseline: {args.home_name} vs {args.away_name}")
    print()
    print(f"- Home lambda: {output['fitted_lambdas']['home']:.2f}")
    print(f"- Away lambda: {output['fitted_lambdas']['away']:.2f}")
    print(f"- Total lambda: {output['fitted_lambdas']['total']:.2f}")
    print()
    print("| Market | No-vig target | Fitted model |")
    print("|---|---:|---:|")
    for key, label in (("home", args.home_name), ("draw", "Draw"), ("away", args.away_name), ("under_2_5", "Under 2.5")):
        print(f"| {label} | {pct(output['market_no_vig'][key])} | {pct(output['fitted_probabilities'][key])} |")
    print()
    print("Use this as a market-pricing baseline, then adjust with independent team and lineup evidence.")


if __name__ == "__main__":
    main()
