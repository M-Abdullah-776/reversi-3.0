"""AI components for Reversi: Logic-based FOL advisor, Minimax+Alpha-Beta search, and GA weight tuner."""

from reversi.ai.genetic_tuner import (
    DEFAULT_WEIGHTS,
    HeuristicWeights,
    load_evolved_weights,
    run_genetic_tuning,
    save_evolved_weights,
)
from reversi.ai.logic_advisor import FOLStrategicAdvisor, MoveAdvice
from reversi.ai.minimax_ai import AI_PROFILES, AIProfile, MinimaxAlphaBetaAI, SearchMetrics

__all__ = [
    "AIProfile",
    "AI_PROFILES",
    "DEFAULT_WEIGHTS",
    "FOLStrategicAdvisor",
    "HeuristicWeights",
    "MinimaxAlphaBetaAI",
    "MoveAdvice",
    "SearchMetrics",
    "load_evolved_weights",
    "run_genetic_tuning",
    "save_evolved_weights",
]
