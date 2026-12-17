"""Command-line interface: assess, rank, grid, sensitivity, inputs, report."""

from __future__ import annotations

import argparse
import json
import sys

from .harm import (
    CHANNELS,
    DEFAULT_REPEAT_FACTORS,
    VictimProfile,
    assess_payment,
    sensitivity_analysis,
)
from .inputs import load_inputs
from .interventions import rank_interventions, targeting_grid
from .report import build_report


def _add_payment_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--amount", type=float, default=50_000.0)
    parser.add_argument("--channel", choices=sorted(CHANNELS), default="bank_transfer")
    parser.add_argument(
        "--scam-type", choices=sorted(DEFAULT_REPEAT_FACTORS), default="investment"
    )
    parser.add_argument("--age", type=int, default=72)
    parser.add_argument("--liquid-wealth", type=float, default=150_000.0)
    parser.add_argument("--annual-income", type=float, default=45_000.0)


def _profile(args: argparse.Namespace) -> VictimProfile:
    return VictimProfile(
        age=args.age, liquid_wealth=args.liquid_wealth,
        annual_income=args.annual_income,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="beyond-victimization",
        description=(
            "Beyond Victimization loss model: expected harm beyond money "
            "sent for older-victim scam payments (scenario model, "
            "research-in-progress)."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_assess = sub.add_parser("assess", help="harm breakdown for one payment")
    _add_payment_args(p_assess)

    p_rank = sub.add_parser("rank", help="rank interventions for one payment")
    _add_payment_args(p_rank)
    p_rank.add_argument("--p-scam", type=float, default=0.05)

    p_grid = sub.add_parser("grid", help="prevention-targeting grid")
    p_grid.add_argument("--p-scam", type=float, default=0.05)
    p_grid.add_argument(
        "--scam-type", choices=sorted(DEFAULT_REPEAT_FACTORS), default="investment"
    )

    p_sens = sub.add_parser(
        "sensitivity", help="one-at-a-time sensitivity of total harm"
    )
    _add_payment_args(p_sens)

    sub.add_parser("inputs", help="list provenance-tracked cited inputs")

    p_report = sub.add_parser("report", help="generate report bundle")
    _add_payment_args(p_report)
    p_report.add_argument("--p-scam", type=float, default=0.05)
    p_report.add_argument("--out", default="results/report")
    p_report.add_argument("--seed", type=int, default=20261217)

    args = parser.parse_args(argv)
    try:
        if args.command == "assess":
            harm = assess_payment(
                args.amount, args.channel, args.scam_type, _profile(args)
            )
            print(json.dumps(harm.to_dict(), indent=2))
        elif args.command == "rank":
            frame = rank_interventions(
                args.amount, args.p_scam, args.channel, args.scam_type,
                _profile(args),
            )
            print(frame.to_string(index=False))
        elif args.command == "grid":
            frame = targeting_grid(scam_type=args.scam_type, p_scam=args.p_scam)
            print(frame.to_string(index=False))
        elif args.command == "sensitivity":
            rows = sensitivity_analysis(
                args.amount, args.channel, args.scam_type, _profile(args)
            )
            print(json.dumps(rows, indent=2))
        elif args.command == "inputs":
            for row in load_inputs():
                print(f"{row['id']}: {row['value']} {row['unit']} — {row['source']}")
        elif args.command == "report":
            paths = build_report(
                args.out, amount=args.amount, channel=args.channel,
                scam_type=args.scam_type, p_scam=args.p_scam,
                profile=_profile(args), seed=args.seed,
            )
            for name, path in paths.items():
                print(f"{name}: {path}")
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
