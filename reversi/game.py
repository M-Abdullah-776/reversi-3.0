"""Core Reversi (Othello) board state, move validation, and game rules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

EMPTY, BLACK, WHITE = 0, 1, -1
BOARD_SIZE = 8
DIRECTIONS = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))

Move = Tuple[int, int]


def opponent_of(player: int) -> int:
    """Return the opposing player constant (BLACK <-> WHITE)."""
    if player in (BLACK, WHITE):
        return -player
    raise ValueError(f"Invalid player: {player}")


def player_name(player: int) -> str:
    """Return human-readable color name for a player constant."""
    return {BLACK: "Black", WHITE: "White"}.get(player, "Empty")


@dataclass
class MoveResult:
    """Result of applying a move on the Reversi board."""

    row: int
    col: int
    player: int
    flipped: List[Move]
    next_player: Optional[int]
    passed: bool
    game_over: bool


class ReversiBoard:
    """Represents an 8x8 Reversi board and enforces official Othello rules."""

    def __init__(self, grid: Optional[List[List[int]]] = None, current_player: int = BLACK) -> None:
        if grid is not None:
            if len(grid) != BOARD_SIZE or any(len(r) != BOARD_SIZE for r in grid):
                raise ValueError("Board grid must be 8x8.")
            self.grid = [row[:] for row in grid]
        else:
            self.grid = [[EMPTY] * BOARD_SIZE for _ in range(BOARD_SIZE)]
            self.grid[3][3], self.grid[3][4] = BLACK, WHITE
            self.grid[4][3], self.grid[4][4] = WHITE, BLACK
        self.current_player = current_player
        self.last_move: Optional[Move] = None
        self.move_history: List[Tuple[int, Optional[Move], int]] = []

    def clone(self) -> "ReversiBoard":
        """Create a fast deep copy of the board state."""
        copy_board = ReversiBoard(self.grid, self.current_player)
        copy_board.last_move = self.last_move
        copy_board.move_history = self.move_history[:]
        return copy_board

    @staticmethod
    def in_bounds(row: int, col: int) -> bool:
        return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE

    def get_flips(self, row: int, col: int, player: int) -> List[Move]:
        """Return all opponent coordinates flipped if `player` plays at (row, col)."""
        if not self.in_bounds(row, col) or self.grid[row][col] != EMPTY:
            return []

        opp = opponent_of(player)
        flipped: List[Move] = []
        for dr, dc in DIRECTIONS:
            line: List[Move] = []
            r, c = row + dr, col + dc
            while self.in_bounds(r, c) and self.grid[r][c] == opp:
                line.append((r, c))
                r += dr
                c += dc
            if line and self.in_bounds(r, c) and self.grid[r][c] == player:
                flipped.extend(line)
        return flipped

    def get_valid_moves(self, player: Optional[int] = None) -> Dict[Move, List[Move]]:
        """Return a mapping {(row, col): [flipped_coords]} for all legal moves."""
        target = self.current_player if player is None else player
        moves: Dict[Move, List[Move]] = {}
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.grid[r][c] == EMPTY:
                    flips = self.get_flips(r, c, target)
                    if flips:
                        moves[(r, c)] = flips
        return moves

    def is_valid_move(self, row: int, col: int, player: Optional[int] = None) -> bool:
        """Return True if placing a disc at (row, col) is legal."""
        target = self.current_player if player is None else player
        return bool(self.get_flips(row, col, target))

    def make_move(self, row: int, col: int) -> MoveResult:
        """Apply a legal move for current_player, flip discs, and advance turn."""
        player = self.current_player
        flips = self.get_flips(row, col, player)
        if not flips:
            raise ValueError(f"Illegal move ({row}, {col}) for {player_name(player)}.")

        self.grid[row][col] = player
        for fr, fc in flips:
            self.grid[fr][fc] = player

        self.last_move = (row, col)
        self.move_history.append((player, (row, col), len(flips)))

        opp = opponent_of(player)
        if self.get_valid_moves(opp):
            self.current_player = opp
            next_player, passed, game_over = opp, False, False
        elif self.get_valid_moves(player):
            # Opponent has no legal moves and must pass
            self.move_history.append((opp, None, 0))
            next_player, passed, game_over = player, True, False
        else:
            next_player, passed, game_over = None, False, True

        return MoveResult(row, col, player, flips, next_player, passed, game_over)

    def count_discs(self) -> Tuple[int, int]:
        """Return (black_count, white_count)."""
        black = sum(cell == BLACK for row in self.grid for cell in row)
        white = sum(cell == WHITE for row in self.grid for cell in row)
        return black, white

    def is_game_over(self) -> bool:
        """Return True when neither Black nor White has any legal moves."""
        return not self.get_valid_moves(BLACK) and not self.get_valid_moves(WHITE)

    def get_winner(self) -> Optional[int]:
        """Return BLACK, WHITE, or None for a draw."""
        black, white = self.count_discs()
        if black != white:
            return BLACK if black > white else WHITE
        return None

    @staticmethod
    def format_coord(move: Move) -> str:
        """Format (row, col) in algebraic notation (e.g. D3)."""
        return f"{chr(ord('A') + move[1])}{move[0] + 1}"
