"""AI Lab Project Evaluation & Benchmarking Suite for Reversi AI."""

from __future__ import annotations

import time
from typing import Tuple

from reversi.ai.genetic_tuner import run_genetic_tuning
from reversi.ai.logic_advisor import FOLStrategicAdvisor
from reversi.ai.minimax_ai import MinimaxAlphaBetaAI
from reversi.game import BLACK, WHITE, ReversiBoard


def benchmark_pruning(depth: int = 3) -> None:
    """Compare Plain Minimax, Alpha-Beta, and Alpha-Beta + FOL Ordering."""
    print("=" * 70)
    print(f"1. SEARCH EFFICIENCY BENCHMARK (Depth {depth}, Mid-Opening Position)")
    print("=" * 70)

    board = ReversiBoard()
    for mv in ((2, 3), (2, 2), (3, 2), (4, 2)):
        if board.is_valid_move(*mv):
            board.make_move(*mv)

    configs = [
        ("Plain Minimax", False, False),
        ("Minimax + Alpha-Beta", True, False),
        ("Minimax + Alpha-Beta + FOL Ordering", True, True),
    ]

    baseline_nodes = None
    for label, use_ab, use_fol in configs:
        ai = MinimaxAlphaBetaAI(
            depth=depth, use_alpha_beta=use_ab, use_ids=False,
            use_fol_ordering=use_fol, time_limit_sec=None,
        )
        t0 = time.perf_counter()
        move, metrics = ai.choose_move(board)
        ms = (time.perf_counter() - t0) * 1000.0
        if baseline_nodes is None:
            baseline_nodes = max(1, metrics.nodes_expanded)
        reduction = (1.0 - metrics.nodes_expanded / baseline_nodes) * 100.0
        coord = ReversiBoard.format_coord(move) if move else "-"
        print(
            f"{label:<36} | Move: {coord} | Nodes: {metrics.nodes_expanded:>6} | "
            f"Pruned: {metrics.pruned_branches:>5} | Time: {ms:>6.2f} ms | "
            f"Reduction: {reduction:>5.1f}%"
        )
    print()


def play_ai_match(black_ai: MinimaxAlphaBetaAI, white_ai: MinimaxAlphaBetaAI) -> Tuple[int, int, int]:
    """Play one complete game between two AI agents; returns (winner_or_0, black_cnt, white_cnt)."""
    board = ReversiBoard()
    while not board.is_game_over():
        agent = black_ai if board.current_player == BLACK else white_ai
        move, _ = agent.choose_move(board, board.current_player)
        if move is None:
            break
        board.make_move(*move)
    b_cnt, w_cnt = board.count_discs()
    return board.get_winner() or 0, b_cnt, w_cnt


def benchmark_tournament(games_per_pair: int = 4) -> None:
    """Evaluate Win/Loss/Draw behavior across AI difficulty profiles."""
    print("=" * 70)
    print(f"2. GAME AI TOURNAMENT EVALUATION ({games_per_pair} games per matchup)")
    print("=" * 70)

    matchups = [
        ("bill", "alex", "Bill (Depth 3 Alpha-Beta) vs Alex (Depth 1)"),
        ("sophia", "bill", "Sophia (Depth 5 IDS) vs Bill (Depth 3)"),
    ]

    for strong_key, weak_key, title in matchups:
        strong_wins = weak_wins = draws = 0
        for g in range(games_per_pair):
            strong_ai = MinimaxAlphaBetaAI.from_profile(strong_key)
            weak_ai = MinimaxAlphaBetaAI.from_profile(weak_key)
            black_ai, white_ai = (strong_ai, weak_ai) if g % 2 == 0 else (weak_ai, strong_ai)
            strong_color = BLACK if g % 2 == 0 else WHITE

            winner, _, _ = play_ai_match(black_ai, white_ai)
            if winner == strong_color:
                strong_wins += 1
            elif winner == 0:
                draws += 1
            else:
                weak_wins += 1
        print(f"{title:<44} -> Wins: {strong_wins}, Losses: {weak_wins}, Draws: {draws}")
    print()


def demonstrate_fol_reasoning() -> None:
    """Print an example First-Order Logic rule evaluation on a tactical board."""
    print("=" * 70)
    print("3. FIRST-ORDER LOGIC (FOL) STRATEGIC RULE EVALUATION")
    print("=" * 70)
    board = ReversiBoard()
    board.grid[0][1], board.grid[0][2] = WHITE, BLACK
    board.grid[1][1] = 0
    board.grid[2][2], board.grid[3][3] = WHITE, BLACK

    for adv in FOLStrategicAdvisor().rank_moves(board, player=BLACK)[:5]:
        coord = ReversiBoard.format_coord(adv.move)
        print(f"  Move {coord} | Priority: {adv.priority_score:>6.1f} | {adv.summary}")
    print()


def run_ga_experiment() -> None:
    """Run Genetic Algorithm heuristic weight optimization and print convergence."""
    print("=" * 70)
    print("4. GENETIC ALGORITHM (GA) WEIGHT OPTIMIZATION")
    print("=" * 70)
    result = run_genetic_tuning(population_size=6, generations=4, search_depth=1, save=True)
    for gen, best_f, avg_f in result.generation_history:
        print(f"  Generation {gen}: Best Fitness = {best_f:.3f} | Avg Fitness = {avg_f:.3f}")
    print(f"  Evolved Weights: {result.best_weights}")
    print(f"  Elapsed: {result.elapsed_seconds:.2f}s\n")


def run_all_evaluations() -> None:
    benchmark_pruning(depth=3)
    benchmark_tournament(games_per_pair=2)
    demonstrate_fol_reasoning()
    run_ga_experiment()


if __name__ == "__main__":
    run_all_evaluations()
