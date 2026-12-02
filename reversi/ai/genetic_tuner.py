"""Genetic Algorithm (GA) Heuristic Weight Optimizer for Reversi AI."""

from __future__ import annotations

import json
import random
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

from reversi.game import BLACK, WHITE, ReversiBoard

WEIGHTS_FILE = Path(__file__).resolve().parent.parent.parent / "evolved_weights.json"
_MIN_BOUNDS = (0.1, 1.0, 0.5, 0.0, 0.5, 0.5)


@dataclass(frozen=True)
class HeuristicWeights:
    """Weights vector optimized by the Genetic Algorithm."""

    positional: float = 1.0
    corner: float = 28.0
    mobility: float = 14.0
    frontier: float = 8.0
    stability: float = 18.0
    parity: float = 12.0

    def as_list(self) -> List[float]:
        return list(asdict(self).values())

    @classmethod
    def from_list(cls, values: List[float]) -> "HeuristicWeights":
        clamped = [max(low, round(val, 3)) for val, low in zip(values, _MIN_BOUNDS)]
        return cls(*clamped)


DEFAULT_WEIGHTS = HeuristicWeights()


def save_evolved_weights(
    weights: HeuristicWeights,
    path: Path = WEIGHTS_FILE,
    metadata: Optional[Dict[str, object]] = None,
) -> bool:
    """Persist evolved heuristic weights to JSON; returns True if saved."""
    payload = {"weights": asdict(weights), "metadata": metadata or {}}
    try:
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        return True
    except OSError:
        return False


def load_evolved_weights(path: Path = WEIGHTS_FILE) -> HeuristicWeights:
    """Load evolved heuristic weights if saved, otherwise return defaults."""
    if not path.exists():
        return DEFAULT_WEIGHTS
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        raw = data.get("weights", data)
        defaults = asdict(DEFAULT_WEIGHTS)
        return HeuristicWeights(**{k: float(raw.get(k, v)) for k, v in defaults.items()})
    except (OSError, ValueError, TypeError, AttributeError):
        return DEFAULT_WEIGHTS


@dataclass
class GAResult:
    """Summary of a Genetic Algorithm weight optimization run."""

    best_weights: HeuristicWeights
    best_fitness: float
    generation_history: List[Tuple[int, float, float]]
    elapsed_seconds: float


def _play_eval_match(
    candidate: HeuristicWeights,
    opponent: HeuristicWeights,
    depth: int = 2,
    rng: Optional[random.Random] = None,
) -> float:
    """Play a 2-game home-and-away match between two weight vectors."""
    from reversi.ai.minimax_ai import MinimaxAlphaBetaAI

    ai_cand = MinimaxAlphaBetaAI(depth=depth, weights=candidate, use_ids=False)
    ai_opp = MinimaxAlphaBetaAI(depth=depth, weights=opponent, use_ids=False)

    total_score = 0.0
    for cand_color in (BLACK, WHITE):
        board = ReversiBoard()
        if rng is not None:
            for _ in range(2):
                moves = list(board.get_valid_moves().keys())
                if moves:
                    board.make_move(*rng.choice(moves))

        while not board.is_game_over():
            active_ai = ai_cand if board.current_player == cand_color else ai_opp
            move, _ = active_ai.choose_move(board, board.current_player)
            if move is None:
                break
            board.make_move(*move)

        black_cnt, white_cnt = board.count_discs()
        diff = (black_cnt - white_cnt) if cand_color == BLACK else (white_cnt - black_cnt)
        if diff > 0:
            total_score += 1.0 + diff / 128.0
        elif diff == 0:
            total_score += 0.5
        else:
            total_score += max(0.0, 0.25 + diff / 256.0)

    return total_score


def run_genetic_tuning(
    population_size: int = 8,
    generations: int = 5,
    search_depth: int = 2,
    seed: int = 42,
    progress_callback: Optional[Callable[[int, int, float], None]] = None,
    save: bool = True,
) -> GAResult:
    """Run a Genetic Algorithm to evolve Reversi heuristic evaluation weights."""
    start_time = time.perf_counter()
    rng = random.Random(seed)

    base_genes = DEFAULT_WEIGHTS.as_list()
    population: List[HeuristicWeights] = [DEFAULT_WEIGHTS]
    for _ in range(max(1, population_size - 1)):
        genes = [g * rng.uniform(0.5, 1.75) for g in base_genes]
        population.append(HeuristicWeights.from_list(genes))

    anchors = [
        DEFAULT_WEIGHTS,
        HeuristicWeights(positional=1.5, corner=35.0, mobility=8.0, frontier=5.0, stability=12.0, parity=18.0),
    ]

    history: List[Tuple[int, float, float]] = []
    best_weights = DEFAULT_WEIGHTS
    best_fitness = -1.0

    for gen in range(1, generations + 1):
        scores = []
        for idx, chrom in enumerate(population):
            peer = population[(idx + 1) % len(population)]
            fit = sum(_play_eval_match(chrom, opp, depth=search_depth, rng=rng) for opp in anchors + [peer])
            scores.append(fit)

        ranked = sorted(zip(population, scores), key=lambda pair: pair[1], reverse=True)
        gen_best_w, gen_best_f = ranked[0]
        avg_f = sum(scores) / len(scores)
        history.append((gen, round(gen_best_f, 4), round(avg_f, 4)))

        if gen_best_f >= best_fitness:
            best_fitness, best_weights = gen_best_f, gen_best_w

        if progress_callback is not None:
            progress_callback(gen, generations, gen_best_f)

        # Elitism + tournament selection + uniform crossover + mutation
        next_pop = [w for w, _ in ranked[:2]]
        k = min(3, len(ranked))
        while len(next_pop) < population_size:
            p1 = max(rng.sample(ranked, k=k), key=lambda x: x[1])[0].as_list()
            p2 = max(rng.sample(ranked, k=k), key=lambda x: x[1])[0].as_list()
            child = [p1[i] if rng.random() < 0.5 else p2[i] for i in range(len(p1))]
            child = [v * rng.uniform(0.8, 1.25) if rng.random() < 0.35 else v for v in child]
            next_pop.append(HeuristicWeights.from_list(child))

        population = next_pop

    elapsed = time.perf_counter() - start_time
    if save:
        save_evolved_weights(
            best_weights,
            metadata={
                "best_fitness": round(best_fitness, 4),
                "generations": generations,
                "population_size": population_size,
                "elapsed_seconds": round(elapsed, 2),
            },
        )

    return GAResult(best_weights, best_fitness, history, elapsed)
