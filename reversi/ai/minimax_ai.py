"""Minimax with Alpha-Beta Pruning, Iterative Deepening, and Heuristic Evaluation."""

from __future__ import annotations

import math
import random
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

from reversi.ai.genetic_tuner import DEFAULT_WEIGHTS, HeuristicWeights, load_evolved_weights
from reversi.ai.logic_advisor import CORNERS, FOLStrategicAdvisor
from reversi.game import BLACK, BOARD_SIZE, DIRECTIONS, EMPTY, Move, ReversiBoard, opponent_of

POSITION_WEIGHTS: Tuple[Tuple[int, ...], ...] = (
    (120, -20, 20, 5, 5, 20, -20, 120),
    (-20, -40, -5, -5, -5, -5, -40, -20),
    (20, -5, 15, 3, 3, 15, -5, 20),
    (5, -5, 3, 3, 3, 3, -5, 5),
    (5, -5, 3, 3, 3, 3, -5, 5),
    (20, -5, 15, 3, 3, 15, -5, 20),
    (-20, -40, -5, -5, -5, -5, -40, -20),
    (120, -20, 20, 5, 5, 20, -20, 120),
)


@dataclass(frozen=True)
class AIProfile:
    """Configuration for a named Reversi AI opponent."""

    key: str
    name: str
    title: str
    depth: int
    time_limit_sec: float
    use_ids: bool
    use_evolved_weights: bool
    randomness: float
    description: str


AI_PROFILES: Dict[str, AIProfile] = {
    "alex": AIProfile("alex", "Alex", "Beginner (Depth 1)", 1, 0.35, False, False, 0.15,
                      "Shallow Minimax search with slight positional noise."),
    "bill": AIProfile("bill", "Bill", "Intermediate (Alpha-Beta Depth 3)", 3, 0.9, True, False, 0.0,
                      "Minimax + Alpha-Beta Pruning + FOL move ordering (Depth 3)."),
    "sophia": AIProfile("sophia", "Sophia", "Advanced (IDS Alpha-Beta Depth 5)", 5, 1.6, True, False, 0.0,
                        "Iterative Deepening Alpha-Beta with mobility & stability evaluation."),
    "aria": AIProfile("aria", "Aria", "Master (GA-Tuned Alpha-Beta Depth 6)", 6, 2.2, True, True, 0.0,
                      "Genetic-Algorithm tuned heuristic + IDS Alpha-Beta + FOL pruning."),
}


@dataclass
class SearchMetrics:
    """Telemetry recorded during a single AI move search."""

    nodes_expanded: int = 0
    pruned_branches: int = 0
    completed_depth: int = 0
    elapsed_ms: float = 0.0
    best_score: float = 0.0
    fol_rules: List[str] = field(default_factory=list)
    algorithm: str = "Minimax + Alpha-Beta + IDS"


class _SearchTimeout(Exception):
    """Raised when Iterative Deepening exceeds its time budget."""


def _normalized_diff(a: float, b: float) -> float:
    return 100.0 * (a - b) / (a + b) if (a + b) > 0 else 0.0


class MinimaxAlphaBetaAI:
    """Adversarial search agent combining Minimax, Alpha-Beta Pruning, IDS, and FOL."""

    def __init__(
        self,
        depth: int = 3,
        weights: Optional[HeuristicWeights] = None,
        use_alpha_beta: bool = True,
        use_ids: bool = True,
        use_fol_ordering: bool = True,
        time_limit_sec: Optional[float] = 1.2,
        randomness: float = 0.0,
        seed: Optional[int] = None,
    ) -> None:
        self.depth = max(1, depth)
        self.weights = weights if weights is not None else DEFAULT_WEIGHTS
        self.use_alpha_beta = use_alpha_beta
        self.use_ids = use_ids
        self.use_fol_ordering = use_fol_ordering
        self.time_limit_sec = time_limit_sec
        self.randomness = randomness
        self._rng = random.Random(seed)
        self.fol_advisor = FOLStrategicAdvisor()

    @classmethod
    def from_profile(cls, profile_key: str) -> "MinimaxAlphaBetaAI":
        profile = AI_PROFILES.get(profile_key, AI_PROFILES["bill"])
        weights = load_evolved_weights() if profile.use_evolved_weights else DEFAULT_WEIGHTS
        return cls(
            depth=profile.depth,
            weights=weights,
            use_ids=profile.use_ids,
            time_limit_sec=profile.time_limit_sec,
            randomness=profile.randomness,
        )

    def evaluate_board(self, board: ReversiBoard, maximizing_player: int) -> float:
        """Compute multi-feature heuristic score from `maximizing_player`'s perspective."""
        opp = opponent_of(maximizing_player)
        black_cnt, white_cnt = board.count_discs()
        my_discs, opp_discs = (black_cnt, white_cnt) if maximizing_player == BLACK else (white_cnt, black_cnt)
        total_discs = my_discs + opp_discs

        if board.is_game_over():
            diff = my_discs - opp_discs
            if diff == 0:
                return 0.0
            return (100000.0 if diff > 0 else -100000.0) + diff * 100.0

        grid = board.grid
        pos_score = 0.0
        my_frontier = opp_frontier = 0

        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                cell = grid[r][c]
                if cell == EMPTY:
                    continue
                sign = 1 if cell == maximizing_player else -1
                pos_score += sign * POSITION_WEIGHTS[r][c]

                is_frontier = any(
                    0 <= r + dr < BOARD_SIZE and 0 <= c + dc < BOARD_SIZE and grid[r + dr][c + dc] == EMPTY
                    for dr, dc in DIRECTIONS
                )
                if is_frontier:
                    if cell == maximizing_player:
                        my_frontier += 1
                    else:
                        opp_frontier += 1

        my_corners = opp_corners = my_edges = opp_edges = 0
        for cr, cc in CORNERS:
            cval = grid[cr][cc]
            if cval == maximizing_player:
                my_corners += 1
                my_edges += self._count_corner_edge_run(grid, cr, cc, maximizing_player)
            elif cval == opp:
                opp_corners += 1
                opp_edges += self._count_corner_edge_run(grid, cr, cc, opp)

        corner_score = 25.0 * (my_corners - opp_corners)
        stability_score = 8.0 * (my_edges - opp_edges)
        mobility_score = _normalized_diff(len(board.get_valid_moves(maximizing_player)), len(board.get_valid_moves(opp)))
        frontier_score = _normalized_diff(opp_frontier, my_frontier)
        parity_score = 100.0 * (my_discs - opp_discs) / max(1, total_discs)
        endgame_scale = 0.25 if total_discs < 44 else (1.0 + (total_discs - 44) / 10.0)

        w = self.weights
        return (
            w.positional * pos_score
            + w.corner * corner_score
            + w.mobility * mobility_score
            + w.frontier * frontier_score
            + w.stability * stability_score
            + w.parity * endgame_scale * parity_score
        )

    @staticmethod
    def _count_corner_edge_run(grid: List[List[int]], cr: int, cc: int, player: int) -> int:
        """Count contiguous friendly discs extending along edges from an owned corner."""
        count = 0
        for dr, dc in ((1 if cr == 0 else -1, 0), (0, 1 if cc == 0 else -1)):
            r, c = cr + dr, cc + dc
            while 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE and grid[r][c] == player:
                count += 1
                r += dr
                c += dc
        return count

    def choose_move(self, board: ReversiBoard, player: Optional[int] = None) -> Tuple[Optional[Move], SearchMetrics]:
        """Choose the best legal move for `player` and return (move, SearchMetrics)."""
        target = board.current_player if player is None else player
        valid_moves = board.get_valid_moves(target)
        if not valid_moves:
            return None, SearchMetrics(algorithm=self._algo_label())

        start_time = time.perf_counter()
        deadline = start_time + self.time_limit_sec if (self.use_ids and self.time_limit_sec is not None) else None

        if self.use_fol_ordering:
            ranked = self.fol_advisor.rank_moves(board, valid_moves=valid_moves, player=target)
            ordered_root = [adv.move for adv in ranked]
            advice_map = {adv.move: adv for adv in ranked}
        else:
            ordered_root = list(valid_moves.keys())
            advice_map = {}

        if self.randomness > 0 and self._rng.random() < self.randomness and len(ordered_root) > 1:
            chosen = self._rng.choice(ordered_root)
            elapsed_ms = (time.perf_counter() - start_time) * 1000.0
            rules = advice_map[chosen].matched_rules if chosen in advice_map else []
            return chosen, SearchMetrics(len(ordered_root), 0, 1, round(elapsed_ms, 2), 0.0, rules, self._algo_label())

        best_move, best_score = ordered_root[0], -math.inf
        total_nodes = total_pruned = completed_depth = 0

        for d in (range(1, self.depth + 1) if self.use_ids else [self.depth]):
            counts = [0, 0]  # [nodes, pruned]
            try:
                best_move, best_score = self._search_root(board, target, ordered_root, d, deadline, counts)
                total_nodes += counts[0]
                total_pruned += counts[1]
                completed_depth = d
                if best_move in ordered_root:
                    ordered_root = [best_move] + [m for m in ordered_root if m != best_move]
            except _SearchTimeout:
                total_nodes += counts[0]
                total_pruned += counts[1]
                break

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        rules = advice_map[best_move].matched_rules if best_move in advice_map else []
        return best_move, SearchMetrics(
            total_nodes, total_pruned, completed_depth, round(elapsed_ms, 2),
            round(best_score, 2), rules, self._algo_label(),
        )

    def choose_worst_move(self, board: ReversiBoard, player: Optional[int] = None) -> Tuple[Optional[Move], SearchMetrics]:
        """Choose the lowest-scoring legal move for `player` (used on turn timeout)."""
        target = board.current_player if player is None else player
        valid_moves = board.get_valid_moves(target)
        if not valid_moves:
            return None, SearchMetrics(algorithm="Timeout Penalty (Min Score)")

        start_time = time.perf_counter()
        worst_move: Optional[Move] = None
        worst_score, worst_flips = math.inf, math.inf
        counters = [0, 0]

        for move, flips in valid_moves.items():
            child = board.clone()
            child.current_player = target
            child.make_move(*move)
            counters[0] += 1
            score = self._minimax(
                child, 1, -math.inf, math.inf, child.current_player == target, target, None, counters
            )
            if score < worst_score or (score == worst_score and len(flips) < worst_flips):
                worst_score, worst_flips, worst_move = score, len(flips), move

        elapsed_ms = (time.perf_counter() - start_time) * 1000.0
        advice = self.fol_advisor.evaluate_move(board, worst_move, player=target) if worst_move else None
        return worst_move, SearchMetrics(
            counters[0], counters[1], 2, round(elapsed_ms, 2),
            round(worst_score, 2), advice.matched_rules if advice else [], "Timeout Penalty (Min Score)",
        )

    def _algo_label(self) -> str:
        parts = ["Minimax"]
        if self.use_alpha_beta:
            parts.append("Alpha-Beta")
        if self.use_ids:
            parts.append("IDS")
        if self.use_fol_ordering:
            parts.append("FOL Ordering")
        return " + ".join(parts)

    def _search_root(
        self,
        board: ReversiBoard,
        maximizing_player: int,
        ordered_moves: List[Move],
        depth: int,
        deadline: Optional[float],
        counters: List[int],
    ) -> Tuple[Move, float]:
        best_move, best_val = ordered_moves[0], -math.inf
        alpha = -math.inf

        for move in ordered_moves:
            if deadline is not None and time.perf_counter() >= deadline:
                raise _SearchTimeout()
            child = board.clone()
            child.current_player = maximizing_player
            child.make_move(*move)
            counters[0] += 1
            val = self._minimax(
                child, depth - 1, alpha, math.inf, child.current_player == maximizing_player,
                maximizing_player, deadline, counters,
            )
            if val > best_val:
                best_val, best_move = val, move
            if self.use_alpha_beta:
                alpha = max(alpha, best_val)

        return best_move, best_val

    def _minimax(
        self,
        board: ReversiBoard,
        depth: int,
        alpha: float,
        beta: float,
        maximizing: bool,
        maximizing_player: int,
        deadline: Optional[float],
        counters: List[int],
    ) -> float:
        if deadline is not None and (counters[0] & 63) == 0 and time.perf_counter() >= deadline:
            raise _SearchTimeout()

        if depth <= 0 or board.is_game_over():
            return self.evaluate_board(board, maximizing_player)

        valid_moves = board.get_valid_moves(board.current_player)
        if not valid_moves:
            return self.evaluate_board(board, maximizing_player)

        moves = (
            self.fol_advisor.quick_order_moves(board, valid_moves)
            if self.use_fol_ordering and depth >= 2
            else list(valid_moves.keys())
        )

        value = -math.inf if maximizing else math.inf
        for idx, move in enumerate(moves):
            child = board.clone()
            child.make_move(*move)
            counters[0] += 1
            score = self._minimax(
                child, depth - 1, alpha, beta, child.current_player == maximizing_player,
                maximizing_player, deadline, counters,
            )
            if maximizing:
                value = max(value, score)
                if self.use_alpha_beta:
                    alpha = max(alpha, value)
            else:
                value = min(value, score)
                if self.use_alpha_beta:
                    beta = min(beta, value)

            if self.use_alpha_beta and alpha >= beta:
                counters[1] += len(moves) - idx - 1
                break
        return value
