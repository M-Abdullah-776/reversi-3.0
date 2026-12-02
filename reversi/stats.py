"""Persistent Statistics & AI Performance Tracking for Reversi."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path

STATS_FILE = Path(__file__).resolve().parent.parent / "stats.json"


@dataclass
class GameStatistics:
    """Stores cumulative human vs AI and AI telemetry stats."""

    games_played: int = 0
    wins: int = 0
    losses: int = 0
    draws: int = 0
    highest_score: int = 0
    total_ai_moves: int = 0
    total_nodes_expanded: int = 0
    total_branches_pruned: int = 0
    total_ai_time_ms: float = 0.0

    @property
    def win_rate(self) -> float:
        return (self.wins / self.games_played) * 100.0 if self.games_played else 0.0

    @property
    def avg_nodes_per_move(self) -> float:
        return self.total_nodes_expanded / self.total_ai_moves if self.total_ai_moves else 0.0

    @property
    def avg_time_ms(self) -> float:
        return self.total_ai_time_ms / self.total_ai_moves if self.total_ai_moves else 0.0

    @property
    def pruning_rate(self) -> float:
        total = self.total_nodes_expanded + self.total_branches_pruned
        return (self.total_branches_pruned / total) * 100.0 if total else 0.0

    def record_ai_move(self, nodes: int, pruned: int, elapsed_ms: float) -> None:
        self.total_ai_moves += 1
        self.total_nodes_expanded += nodes
        self.total_branches_pruned += pruned
        self.total_ai_time_ms += elapsed_ms

    def record_game_result(self, human_score: int, ai_score: int) -> None:
        self.games_played += 1
        self.highest_score = max(self.highest_score, human_score)
        if human_score > ai_score:
            self.wins += 1
        elif human_score < ai_score:
            self.losses += 1
        else:
            self.draws += 1


def load_stats(path: Path = STATS_FILE) -> GameStatistics:
    """Load saved statistics from disk or return fresh defaults."""
    if not path.exists():
        return GameStatistics()
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        defaults = asdict(GameStatistics())
        return GameStatistics(**{k: type(v)(raw.get(k, v)) for k, v in defaults.items()})
    except (OSError, ValueError, TypeError, AttributeError):
        return GameStatistics()


def save_stats(stats: GameStatistics, path: Path = STATS_FILE) -> None:
    """Write statistics JSON to disk."""
    try:
        path.write_text(json.dumps(asdict(stats), indent=2), encoding="utf-8")
    except OSError:
        pass
