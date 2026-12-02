"""Entry point for the SkyBlue Reversi AI Game."""

from __future__ import annotations

import argparse

from reversi.gui import launch_gui


def main() -> None:
    parser = argparse.ArgumentParser(description="SkyBlue Reversi with AI (Minimax + Alpha-Beta + FOL + GA)")
    parser.add_argument(
        "--eval",
        action="store_true",
        help="Run AI evaluation benchmark in the console instead of launching the GUI.",
    )
    parser.add_argument(
        "--tune",
        action="store_true",
        help="Run Genetic Algorithm heuristic weight tuning before exiting.",
    )
    args = parser.parse_args()

    if args.tune:
        from evaluate_ai import run_ga_experiment

        run_ga_experiment()
        return

    if args.eval:
        from evaluate_ai import run_all_evaluations

        run_all_evaluations()
        return

    launch_gui()


if __name__ == "__main__":
    main()
