"""First-Order Logic (FOL) Rule-Based Strategic Advisor for Reversi."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

from reversi.game import BOARD_SIZE, DIRECTIONS, EMPTY, Move, ReversiBoard, opponent_of

CORNERS: Tuple[Move, ...] = ((0, 0), (0, 7), (7, 0), (7, 7))

X_SQUARE_TO_CORNER: Dict[Move, Move] = {
    (1, 1): (0, 0), (1, 6): (0, 7), (6, 1): (7, 0), (6, 6): (7, 7),
}

C_SQUARE_TO_CORNER: Dict[Move, Move] = {
    (0, 1): (0, 0), (1, 0): (0, 0),
    (0, 6): (0, 7), (1, 7): (0, 7),
    (6, 0): (7, 0), (7, 1): (7, 0),
    (6, 7): (7, 7), (7, 6): (7, 7),
}


@dataclass(frozen=True)
class MoveAdvice:
    """FOL evaluation result for a single legal move."""

    move: Move
    priority_score: float
    matched_rules: List[str]
    summary: str


class FOLStrategicAdvisor:
    """Evaluates Reversi moves using First-Order Logic predicates and rules."""

    @staticmethod
    def is_corner(move: Move) -> bool:
        return move in CORNERS

    @staticmethod
    def is_edge(move: Move) -> bool:
        return move[0] in (0, BOARD_SIZE - 1) or move[1] in (0, BOARD_SIZE - 1)

    @staticmethod
    def _threatens_empty_corner(board: ReversiBoard, move: Move, table: Dict[Move, Move]) -> bool:
        corner = table.get(move)
        return corner is not None and board.grid[corner[0]][corner[1]] == EMPTY

    @staticmethod
    def is_x_square_danger(board: ReversiBoard, move: Move) -> bool:
        return FOLStrategicAdvisor._threatens_empty_corner(board, move, X_SQUARE_TO_CORNER)

    @staticmethod
    def is_c_square_danger(board: ReversiBoard, move: Move) -> bool:
        return FOLStrategicAdvisor._threatens_empty_corner(board, move, C_SQUARE_TO_CORNER)

    @staticmethod
    def is_anchored_edge(board: ReversiBoard, move: Move, player: int) -> bool:
        if not FOLStrategicAdvisor.is_edge(move) or move in CORNERS:
            return False
        r, c = move
        return any(board.grid[cr][cc] == player and (r == cr or c == cc) for cr, cc in CORNERS)

    @staticmethod
    def count_frontier_neighbors(board: ReversiBoard, move: Move) -> int:
        r, c = move
        return sum(
            1
            for dr, dc in DIRECTIONS
            if board.in_bounds(r + dr, c + dc) and board.grid[r + dr][c + dc] == EMPTY
        )

    def evaluate_move(
        self,
        board: ReversiBoard,
        move: Move,
        flips: Optional[List[Move]] = None,
        player: Optional[int] = None,
    ) -> MoveAdvice:
        """Fire FOL rules for `move` on `board` and return priority + explanations."""
        target = board.current_player if player is None else player
        opp = opponent_of(target)
        flip_list = flips if flips is not None else board.get_flips(move[0], move[1], target)

        score = 0.0
        rules: List[str] = []

        if self.is_corner(move):
            score += 120.0
            rules.append("Corner(m) -> Irrevocable corner anchor (+120)")
        if self.is_anchored_edge(board, move, target):
            score += 35.0
            rules.append("AnchoredEdge(s, m, p) -> Stable corner-linked edge (+35)")
        if self.is_x_square_danger(board, move):
            score -= 75.0
            rules.append("XSquareRisk(s, m) -> Avoid giving opponent corner (-75)")
        if self.is_c_square_danger(board, move):
            score -= 35.0
            rules.append("CSquareRisk(s, m) -> Vulnerable C-square near empty corner (-35)")

        frontier_adj = self.count_frontier_neighbors(board, move)
        if frontier_adj <= 2:
            score += 12.0
            rules.append("QuietMove(s, m) -> Low frontier exposure (+12)")
        elif frontier_adj >= 5:
            score -= 8.0
            rules.append("HighExposure(s, m) -> Exposes many frontier discs (-8)")

        # Lookahead for forced pass or handing a corner to the opponent
        sim = board.clone()
        sim.current_player = target
        res = sim.make_move(move[0], move[1])
        if res.passed:
            score += 50.0
            rules.append("ForcesPass(s', opp) -> Retains extra turn (+50)")
        else:
            opp_moves = sim.get_valid_moves(opp)
            if any(m in CORNERS for m in opp_moves):
                score -= 90.0
                rules.append("AllowsCorner(s', opp) -> Opponent gains corner next (-90)")
            score += max(-15.0, min(15.0, (6 - len(opp_moves)) * 2.5))

        # Prefer fewer flips early, more flips in the endgame
        total_discs = sum(board.count_discs())
        score += len(flip_list) * (-0.5 if total_discs < 40 else 1.5)

        coord = ReversiBoard.format_coord(move)
        detail = "; ".join(r.split(" -> ")[1] for r in rules[:2]) if rules else "Balanced positional move"
        return MoveAdvice(move=move, priority_score=score, matched_rules=rules, summary=f"{coord}: {detail}")

    def rank_moves(
        self,
        board: ReversiBoard,
        valid_moves: Optional[Dict[Move, List[Move]]] = None,
        player: Optional[int] = None,
    ) -> List[MoveAdvice]:
        """Rank legal moves descending by FOL priority."""
        target = board.current_player if player is None else player
        moves = valid_moves if valid_moves is not None else board.get_valid_moves(target)
        ranked = [self.evaluate_move(board, move, flips=flips, player=target) for move, flips in moves.items()]
        ranked.sort(key=lambda a: a.priority_score, reverse=True)
        return ranked

    def quick_order_moves(self, board: ReversiBoard, valid_moves: Dict[Move, List[Move]]) -> List[Move]:
        """Fast O(k) FOL move ordering inside deep Alpha-Beta nodes."""
        def move_key(item: Tuple[Move, List[Move]]) -> float:
            move, flips = item
            s = len(flips) * 0.25
            if move in CORNERS:
                s += 120.0
            elif self.is_x_square_danger(board, move):
                s -= 75.0
            elif self.is_c_square_danger(board, move):
                s -= 35.0
            elif self.is_edge(move):
                s += 18.0
            return s

        return [move for move, _ in sorted(valid_moves.items(), key=move_key, reverse=True)]
