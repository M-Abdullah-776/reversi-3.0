"""Unit tests for Minimax + Alpha-Beta Pruning, FOL Advisor, and Genetic Algorithm Tuner."""

from reversi.ai.genetic_tuner import HeuristicWeights, run_genetic_tuning
from reversi.ai.logic_advisor import FOLStrategicAdvisor
from reversi.ai.minimax_ai import MinimaxAlphaBetaAI
from reversi.game import BLACK, EMPTY, WHITE, ReversiBoard


def test_alpha_beta_matches_minimax_and_prunes_nodes():
    board = ReversiBoard()
    for mv in ((2, 4), (2, 3), (2, 2)):
        if board.is_valid_move(mv[0], mv[1]):
            board.make_move(mv[0], mv[1])

    plain_ai = MinimaxAlphaBetaAI(
        depth=3, use_alpha_beta=False, use_ids=False, use_fol_ordering=False, time_limit_sec=None
    )
    ab_ai = MinimaxAlphaBetaAI(
        depth=3, use_alpha_beta=True, use_ids=False, use_fol_ordering=True, time_limit_sec=None
    )

    m_plain, met_plain = plain_ai.choose_move(board)
    m_ab, met_ab = ab_ai.choose_move(board)

    assert m_plain is not None and m_ab is not None
    assert met_ab.best_score == met_plain.best_score
    assert met_ab.nodes_expanded < met_plain.nodes_expanded
    assert met_ab.pruned_branches > 0


def test_fol_advisor_prefers_corner_over_x_square():
    grid = [[EMPTY] * 8 for _ in range(8)]
    grid[0][1] = WHITE
    grid[0][2] = BLACK
    grid[2][2] = WHITE
    grid[3][3] = BLACK
    board = ReversiBoard(grid=grid, current_player=BLACK)

    advisor = FOLStrategicAdvisor()
    ranked = advisor.rank_moves(board, player=BLACK)
    assert ranked[0].move == (0, 0)
    assert any("Corner(m)" in r for r in ranked[0].matched_rules)

    x_advice = [a for a in ranked if a.move == (1, 1)][0]
    assert any("XSquareRisk" in r for r in x_advice.matched_rules)
    assert ranked[0].priority_score > x_advice.priority_score


def test_genetic_tuner_runs_and_returns_valid_weights():
    res = run_genetic_tuning(population_size=4, generations=2, search_depth=1, seed=7, save=False)
    assert isinstance(res.best_weights, HeuristicWeights)
    assert len(res.generation_history) == 2
    assert res.best_fitness > 0.0


def test_choose_worst_move_picks_minimum_score_move():
    grid = [[EMPTY] * 8 for _ in range(8)]
    grid[0][1] = WHITE
    grid[0][2] = BLACK
    grid[2][2] = WHITE
    grid[3][3] = BLACK
    board = ReversiBoard(grid=grid, current_player=BLACK)

    ai = MinimaxAlphaBetaAI(depth=2, use_ids=False, time_limit_sec=None)
    best_move, best_metrics = ai.choose_move(board, BLACK)
    worst_move, worst_metrics = ai.choose_worst_move(board, BLACK)

    assert best_move == (0, 0)
    assert worst_move is not None
    assert worst_move != best_move
    assert worst_metrics.best_score <= best_metrics.best_score

