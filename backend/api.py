"""FastAPI backend wrapping ReversiBoard, MinimaxAlphaBetaAI, and FOLStrategicAdvisor."""

from __future__ import annotations

import os
from typing import Dict, List, Literal, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from reversi.ai.logic_advisor import FOLStrategicAdvisor
from reversi.ai.minimax_ai import AI_PROFILES, MinimaxAlphaBetaAI, SearchMetrics
from reversi.game import BLACK, BOARD_SIZE, EMPTY, WHITE, ReversiBoard


def _parse_allowed_origins() -> List[str]:
    raw = os.getenv(
        "ALLOWED_ORIGINS",
        "https://reversi-30.vercel.app,http://localhost:5173,http://127.0.0.1:5173,http://localhost:3000",
    )
    origins = [origin.strip().rstrip("/") for origin in raw.split(",") if origin.strip()]
    return origins or ["https://reversi-30.vercel.app"]


app = FastAPI(
    title="SkyBlue Reversi AI API",
    version="3.0.0",
    description="Minimax + Alpha-Beta Pruning + Iterative Deepening + FOL + GA Reversi backend.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_parse_allowed_origins(),
    allow_origin_regex=os.getenv("ALLOWED_ORIGIN_REGEX", r"https://.*\.vercel\.app"),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BoardStateRequest(BaseModel):
    grid: List[List[int]] = Field(..., description="8x8 board grid containing 0 (empty), 1 (black), or -1 (white)")
    current_player: Literal[1, -1] = Field(BLACK, description="Current player to move (1=Black, -1=White)")


class MoveRequest(BoardStateRequest):
    row: int = Field(..., ge=0, lt=BOARD_SIZE)
    col: int = Field(..., ge=0, lt=BOARD_SIZE)


class AIMoveRequest(BoardStateRequest):
    profile: str = Field("bill", description="AI opponent profile key: alex, bill, sophia, or aria")
    worst_move: bool = Field(False, description="When true, pick the weakest legal move (used for timeout penalties)")


def _build_board(grid: List[List[int]], current_player: int) -> ReversiBoard:
    if len(grid) != BOARD_SIZE or any(len(row) != BOARD_SIZE for row in grid):
        raise HTTPException(status_code=422, detail="Board grid must be 8x8.")
    for row in grid:
        for cell in row:
            if cell not in (EMPTY, BLACK, WHITE):
                raise HTTPException(status_code=422, detail="Grid cells must be 0, 1, or -1.")
    return ReversiBoard(grid=grid, current_player=current_player)


def _serialize_board(board: ReversiBoard) -> Dict[str, object]:
    black_count, white_count = board.count_discs()
    game_over = board.is_game_over()
    valid_moves = (
        [[r, c] for (r, c) in sorted(board.get_valid_moves(board.current_player).keys())]
        if not game_over
        else []
    )
    return {
        "grid": board.grid,
        "current_player": None if game_over else board.current_player,
        "counts": {"black": black_count, "white": white_count},
        "valid_moves": valid_moves,
        "game_over": game_over,
        "winner": board.get_winner() if game_over else None,
        "last_move": list(board.last_move) if board.last_move else None,
    }


def _serialize_metrics(metrics: SearchMetrics) -> Dict[str, object]:
    return {
        "nodes_expanded": metrics.nodes_expanded,
        "pruned_branches": metrics.pruned_branches,
        "completed_depth": metrics.completed_depth,
        "elapsed_ms": round(metrics.elapsed_ms, 2),
        "best_score": round(metrics.best_score, 2),
        "fol_rules": metrics.fol_rules,
        "algorithm": metrics.algorithm,
    }


@app.get("/")
@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "service": "skyblue-reversi-api"}


@app.get("/profiles")
def get_profiles() -> Dict[str, object]:
    return {
        "profiles": [
            {
                "key": p.key,
                "name": p.name,
                "title": p.title,
                "depth": p.depth,
                "time_limit_sec": p.time_limit_sec,
                "use_ids": p.use_ids,
                "use_evolved_weights": p.use_evolved_weights,
                "description": p.description,
            }
            for p in AI_PROFILES.values()
        ]
    }


@app.post("/new-game")
def new_game() -> Dict[str, object]:
    board = ReversiBoard()
    return _serialize_board(board)


@app.post("/move")
def apply_move(payload: MoveRequest) -> Dict[str, object]:
    board = _build_board(payload.grid, payload.current_player)
    if board.is_game_over():
        raise HTTPException(status_code=400, detail="Game is already over.")

    try:
        result = board.make_move(payload.row, payload.col)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    state = _serialize_board(board)
    state.update(
        {
            "move": [result.row, result.col],
            "coord": ReversiBoard.format_coord((result.row, result.col)),
            "player": result.player,
            "flipped": [[r, c] for r, c in result.flipped],
            "passed": result.passed,
        }
    )
    return state


@app.post("/ai-move")
def ai_move(payload: AIMoveRequest) -> Dict[str, object]:
    if payload.profile not in AI_PROFILES:
        raise HTTPException(status_code=400, detail=f"Unknown AI profile '{payload.profile}'.")

    board = _build_board(payload.grid, payload.current_player)
    if board.is_game_over():
        raise HTTPException(status_code=400, detail="Game is already over.")

    engine = MinimaxAlphaBetaAI.from_profile(payload.profile)
    if payload.worst_move:
        chosen, metrics = engine.choose_worst_move(board, board.current_player)
    else:
        chosen, metrics = engine.choose_move(board, board.current_player)

    if chosen is None:
        state = _serialize_board(board)
        state.update(
            {
                "move": None,
                "coord": None,
                "player": payload.current_player,
                "flipped": [],
                "passed": True,
                "metrics": _serialize_metrics(metrics),
            }
        )
        return state

    result = board.make_move(chosen[0], chosen[1])
    state = _serialize_board(board)
    state.update(
        {
            "move": [result.row, result.col],
            "coord": ReversiBoard.format_coord((result.row, result.col)),
            "player": result.player,
            "flipped": [[r, c] for r, c in result.flipped],
            "passed": result.passed,
            "metrics": _serialize_metrics(metrics),
        }
    )
    return state


@app.post("/fol-hint")
def fol_hint(payload: BoardStateRequest) -> Dict[str, object]:
    board = _build_board(payload.grid, payload.current_player)
    advisor = FOLStrategicAdvisor()
    ranked = advisor.rank_moves(board, player=board.current_player)
    if not ranked:
        return {"recommended": None, "top_moves": []}

    serialized = [
        {
            "move": [item.move[0], item.move[1]],
            "coord": ReversiBoard.format_coord(item.move),
            "priority_score": round(item.priority_score, 2),
            "matched_rules": item.matched_rules,
            "summary": item.summary,
        }
        for item in ranked[:5]
    ]
    return {"recommended": serialized[0], "top_moves": serialized}


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT") or "10000")
    uvicorn.run("backend.api:app", host="0.0.0.0", port=port)

