"""Unit tests for Reversi core game rules."""

from reversi.game import BLACK, EMPTY, WHITE, ReversiBoard


def test_initial_board_setup_and_valid_moves():
    board = ReversiBoard()
    assert board.current_player == BLACK
    assert board.count_discs() == (2, 2)
    assert set(board.get_valid_moves(BLACK).keys()) == {(2, 4), (3, 5), (4, 2), (5, 3)}


def test_move_flips_and_turn_switch():
    board = ReversiBoard()
    res = board.make_move(2, 4)
    assert res.flipped == [(3, 4)]
    assert board.grid[2][4] == BLACK
    assert board.grid[3][4] == BLACK
    assert board.count_discs() == (4, 1)
    assert board.current_player == WHITE
    assert not res.passed
    assert not res.game_over


def test_illegal_move_raises():
    board = ReversiBoard()
    try:
        board.make_move(0, 0)
        assert False, "Expected ValueError on illegal move"
    except ValueError:
        pass


def test_pass_when_opponent_has_no_moves():
    # Black plays (0, 2) and still has (7, 5), while White has no legal moves -> forced pass
    grid = [[BLACK] * 8 for _ in range(8)]
    grid[0][1] = WHITE
    grid[0][2] = EMPTY
    grid[7][6] = WHITE
    grid[7][5] = EMPTY

    board = ReversiBoard(grid=grid, current_player=BLACK)
    res = board.make_move(0, 2)
    assert res.passed is True
    assert not res.game_over
    assert board.current_player == BLACK
