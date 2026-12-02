# SkyBlue Reversi — AI Lab Project

A Python + Tkinter Reversi (Othello) desktop game modeled after the classic GUI layout with a **SkyBlue** board theme replacing green, powered by **three integrated AI components**:

1. **Adversarial Game AI (`reversi/ai/minimax_ai.py`)**
   - **Minimax with Alpha-Beta Pruning** and **Iterative Deepening Search (IDS)**
   - Multi-factor heuristic evaluation: static positional matrix, corner ownership, anchored edge stability, mobility, frontier disc exposure, and endgame parity.
   - Tracks nodes expanded, branches pruned, depth reached, and execution time.

2. **Logic-Based Reasoning (`reversi/ai/logic_advisor.py`)**
   - **First-Order Logic (FOL)** strategic predicates (`Corner`, `AnchoredEdge`, `XSquareRisk`, `CSquareRisk`, `QuietMove`, `ForcesPass`, `AllowsCorner`).
   - Directly integrated into Alpha-Beta move ordering to maximize branch pruning, and optionally powers the live **FOL Hint** bar in the GUI.

3. **Evolutionary Optimization (`reversi/ai/genetic_tuner.py`)**
   - **Genetic Algorithm (GA)** that evolves heuristic feature weights through self-play tournament fitness evaluation, tournament selection, uniform crossover, and mutation (powering the Master opponent **Aria**).

---

## Project Structure

- `main.py` — GUI launcher (`--eval` and `--tune` CLI modes also supported)
- `evaluate_ai.py` — AI benchmarking & tournament evaluation script
- `reversi/game.py` — Core 8×8 Reversi rules, outflanking, pass, and win detection
- `reversi/stats.py` — Persistent game & AI telemetry tracking (`stats.json`)
- `reversi/ai/minimax_ai.py` — Minimax, Alpha-Beta Pruning, IDS, and AI profiles (`Alex`, `Bill`, `Sophia`, `Aria`)
- `reversi/ai/logic_advisor.py` — FOL tactical rule engine & move ordering
- `reversi/ai/genetic_tuner.py` — Genetic Algorithm heuristic weight optimizer
- `reversi/gui/app.py` — SkyBlue Tkinter GUI matching the reference layout
- `reversi/gui/avatars.py` — Vector cartoon player/AI avatars
- `reversi/gui/dialogs.py` — `Rules`, `About`, `Options`, `Change player...`, and `Statistics` dialogs
- `tests/` — Pytest unit tests for game rules and AI correctness

---

## Running the Game

```bash
python main.py
```

### Running Tests
```bash
pytest -v
```

### Running AI Lab Evaluation & Benchmarks
```bash
python evaluate_ai.py
```
