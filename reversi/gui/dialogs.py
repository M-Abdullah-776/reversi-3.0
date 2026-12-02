"""Modal dialogs for Rules, About, Options, Change Player, and Statistics."""

from __future__ import annotations

import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Callable, Optional, Tuple

from reversi.ai.genetic_tuner import load_evolved_weights, run_genetic_tuning
from reversi.ai.minimax_ai import AI_PROFILES, MinimaxAlphaBetaAI, SearchMetrics
from reversi.game import BLACK, WHITE, ReversiBoard
from reversi.stats import GameStatistics

BG_COLOR = "#EBF4FC"
TITLE_COLOR = "#0E3B5E"

RULES_SECTIONS = [
    ("1. Goal of the Game", "Finish the game with more discs of your color on the board than your opponent."),
    ("2. Starting the Board",
     "The game is played on an 8x8 board (64 squares). At the start, 4 discs are already "
     "placed in the middle: 2 Black discs and 2 White discs arranged diagonally."),
    ("3. Who Moves First", "Black always takes the first turn, then players take turns one after another."),
    ("4. How to Make a Valid Move",
     "Place a disc on an empty square to trap at least one opponent disc in a straight line "
     "(horizontal, vertical, or diagonal) between your new disc and another disc of your color.\n"
     "• All squares between your two discs must contain opponent discs with no empty gaps.\n"
     "• Faint circle rings on the board show all squares where you are allowed to move."),
    ("5. Flipping Discs",
     "When you place your disc, every opponent disc trapped in a straight line flips to your color."),
    ("6. Passing Your Turn",
     "If you have no legal move, your turn is skipped automatically and your opponent goes again. "
     "You cannot skip a turn when a legal move exists."),
    ("7. Changing Modes & Players",
     "• Single Player: Play against AI opponents (Alex, Bill, Sophia, or Aria) via Options or 'Change player...'.\n"
     "• Multiplayer: Click Multiplayer to play with a friend on the same screen."),
    ("8. Game Over & Winning",
     "The game ends when the board is full or neither player has a legal move. "
     "The player with more discs wins; equal counts result in a draw."),
    ("9. Quick Tips for Beginners",
     "• Capture the 4 corners—once taken, a corner can never be flipped back.\n"
     "• Avoid squares directly next to an empty corner unless safe.\n"
     "• Flipping fewer discs early often gives you more safe move choices later."),
]


def _create_dialog(
    parent: tk.Misc, title: str, heading: str, resizable: bool = False, heading_pt: int = 13
) -> Tuple[tk.Toplevel, tk.Frame]:
    win = tk.Toplevel(parent)
    win.title(title)
    win.configure(bg=BG_COLOR)
    win.resizable(resizable, resizable)
    win.transient(parent)
    win.grab_set()

    frame = tk.Frame(win, bg=BG_COLOR, padx=18, pady=14)
    frame.pack(fill=tk.BOTH, expand=True)
    tk.Label(
        frame, text=heading, font=("Segoe UI", heading_pt, "bold"), bg=BG_COLOR, fg=TITLE_COLOR
    ).pack(anchor="w", pady=(0, 8))
    return win, frame


def _center_dialog(dialog: tk.Toplevel, parent: tk.Misc, width: int, height: int) -> None:
    dialog.update_idletasks()
    w = max(width, dialog.winfo_reqwidth() + 16)
    h = max(height, dialog.winfo_reqheight() + 16)
    px = parent.winfo_rootx() + max(0, (parent.winfo_width() - w) // 2)
    py = parent.winfo_rooty() + max(0, (parent.winfo_height() - h) // 2)
    dialog.geometry(f"{w}x{h}+{max(20, px)}+{max(20, py)}")


def _add_color_radios(parent: tk.Misc, color_var: tk.IntVar, label: str = "Play As:") -> None:
    row = tk.Frame(parent, bg=BG_COLOR)
    row.pack(fill=tk.X, pady=6)
    tk.Label(row, text=label, font=("Segoe UI", 10, "bold"), bg=BG_COLOR).pack(side=tk.LEFT)
    ttk.Radiobutton(row, text="Black (First)", variable=color_var, value=BLACK).pack(side=tk.LEFT, padx=(12, 10))
    ttk.Radiobutton(row, text="White (Second)", variable=color_var, value=WHITE).pack(side=tk.LEFT)


def show_rules_dialog(parent: tk.Misc) -> tk.Toplevel:
    """Display all Reversi / Othello rules with vertical scrolling."""
    win, frame = _create_dialog(parent, "Reversi Rules", "How to Play Reversi (Simple Rules)", resizable=True, heading_pt=14)
    win.minsize(460, 380)

    scroll_wrap = tk.Frame(frame, bg="#FFFFFF", bd=1, relief=tk.SOLID)
    scroll_wrap.pack(fill=tk.BOTH, expand=True)

    scrollbar = ttk.Scrollbar(scroll_wrap, orient=tk.VERTICAL)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    text_box = tk.Text(
        scroll_wrap, wrap=tk.WORD, font=("Segoe UI", 10), bg="#FFFFFF", fg="#1B2A38",
        padx=14, pady=12, relief=tk.FLAT, spacing1=2, spacing3=4, yscrollcommand=scrollbar.set,
    )
    text_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar.config(command=text_box.yview)

    text_box.tag_configure("heading", font=("Segoe UI", 11, "bold"), foreground=TITLE_COLOR, spacing1=8, spacing3=2)
    text_box.tag_configure("body", font=("Segoe UI", 10), foreground="#1B2A38", spacing3=6)
    for title, body in RULES_SECTIONS:
        text_box.insert(tk.END, f"{title}\n", "heading")
        text_box.insert(tk.END, f"{body}\n", "body")
    text_box.config(state=tk.DISABLED)
    text_box.bind("<MouseWheel>", lambda e: text_box.yview_scroll(int(-e.delta / 120), "units"))

    ttk.Button(frame, text="Close", command=win.destroy).pack(pady=(12, 0))
    _center_dialog(win, parent, 540, 480)
    return win


def show_about_dialog(parent: tk.Misc) -> tk.Toplevel:
    """Display project overview and integrated AI techniques."""
    win, frame = _create_dialog(parent, "About Reversi AI", "Reversi — AI Lab Project", heading_pt=14)
    about_text = (
        "An interactive SkyBlue Reversi game implementing multiple Artificial "
        "Intelligence techniques in Python & Tkinter:\n\n"
        "1. Adversarial Search (Game AI):\n"
        "   Minimax search enhanced with Alpha-Beta Pruning and Iterative "
        "Deepening Search (IDS) over positional, corner, mobility, frontier, "
        "edge-stability, and endgame parity heuristics.\n\n"
        "2. Logic-Based Reasoning (First-Order Logic):\n"
        "   Forward-chaining tactical predicates—Corner(m), AnchoredEdge(s,m,p), "
        "XSquareRisk(s,m), CSquareRisk(s,m), ForcesPass(s',opp)—guide Alpha-Beta "
        "move ordering and power the live Strategic Hint advisor.\n\n"
        "3. Evolutionary Optimization (Genetic Algorithm):\n"
        "   Evolves heuristic evaluation weights through tournament selection, "
        "crossover, and mutation for the Master AI profile (Aria)."
    )
    tk.Label(
        frame, text=about_text, justify=tk.LEFT, wraplength=430,
        font=("Segoe UI", 10), bg=BG_COLOR, fg="#1B2A38",
    ).pack(fill=tk.BOTH, expand=True)

    ttk.Button(frame, text="Close", command=win.destroy).pack(pady=(12, 0))
    _center_dialog(win, parent, 470, 370)
    return win


def show_change_player_dialog(
    parent: tk.Misc,
    current_profile: str,
    current_name: str,
    current_human_color: int,
    on_apply: Callable[[str, str, int], None],
) -> tk.Toplevel:
    """Dialog to pick AI opponent, player name, and disc color."""
    win, frame = _create_dialog(parent, "Change Player", "Player & AI Opponent")

    name_row = tk.Frame(frame, bg=BG_COLOR)
    name_row.pack(fill=tk.X, pady=(0, 8))
    tk.Label(name_row, text="Your Name:", font=("Segoe UI", 10), bg=BG_COLOR).pack(side=tk.LEFT)
    name_var = tk.StringVar(value=current_name)
    ttk.Entry(name_row, textvariable=name_var, width=22).pack(side=tk.LEFT, padx=(10, 0))

    color_var = tk.IntVar(value=current_human_color)
    _add_color_radios(frame, color_var, label="Your Disc Color:")

    tk.Label(frame, text="Select AI Opponent:", font=("Segoe UI", 10, "bold"), bg=BG_COLOR).pack(anchor="w", pady=(4, 4))
    profile_var = tk.StringVar(value=current_profile)
    for key, prof in AI_PROFILES.items():
        rb = tk.Frame(frame, bg=BG_COLOR)
        rb.pack(fill=tk.X, pady=2)
        ttk.Radiobutton(rb, text=f"{prof.name} — {prof.title}", variable=profile_var, value=key).pack(anchor="w")
        tk.Label(rb, text=f"    {prof.description}", font=("Segoe UI", 8), bg=BG_COLOR, fg="#455A64").pack(anchor="w")

    btn_row = tk.Frame(frame, bg=BG_COLOR)
    btn_row.pack(fill=tk.X, pady=(12, 0))

    def apply_changes() -> None:
        cleaned = name_var.get().strip() or "You"
        on_apply(profile_var.get(), cleaned[:16], color_var.get())
        win.destroy()

    ttk.Button(btn_row, text="Apply", command=apply_changes).pack(side=tk.RIGHT, padx=(6, 0))
    ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side=tk.RIGHT)
    _center_dialog(win, parent, 440, 385)
    return win


def show_options_dialog(
    parent: tk.Misc,
    current_profile: str,
    human_color: int,
    show_hints: bool,
    show_fol_hint: bool,
    animate_flips: bool,
    on_save: Callable[[str, int, bool, bool, bool], None],
) -> tk.Toplevel:
    """Options dialog for gameplay settings and Genetic Algorithm weight tuning."""
    win, frame = _create_dialog(parent, "Options", "Game & AI Options")

    opp_row = tk.Frame(frame, bg=BG_COLOR)
    opp_row.pack(fill=tk.X, pady=4)
    tk.Label(opp_row, text="AI Opponent:", font=("Segoe UI", 10), bg=BG_COLOR).pack(side=tk.LEFT)
    profile_keys = list(AI_PROFILES.keys())
    profile_labels = [f"{AI_PROFILES[k].name} ({AI_PROFILES[k].title})" for k in profile_keys]
    combo_var = tk.StringVar(value=profile_labels[profile_keys.index(current_profile)])
    ttk.Combobox(opp_row, textvariable=combo_var, values=profile_labels, state="readonly", width=34).pack(side=tk.RIGHT)

    color_var = tk.IntVar(value=human_color)
    _add_color_radios(frame, color_var)

    hints_var = tk.BooleanVar(value=show_hints)
    fol_var = tk.BooleanVar(value=show_fol_hint)
    anim_var = tk.BooleanVar(value=animate_flips)
    for label, var in (
        ("Show legal move circles on board", hints_var),
        ("Show FOL + Alpha-Beta Strategic Hint bar", fol_var),
        ("Animate disc flips", anim_var),
    ):
        ttk.Checkbutton(frame, text=label, variable=var).pack(anchor="w", pady=3)

    ga_box = tk.LabelFrame(frame, text="Genetic Algorithm Weight Tuner", bg=BG_COLOR, fg=TITLE_COLOR, padx=10, pady=8)
    ga_box.pack(fill=tk.X, pady=(10, 6))

    weights = load_evolved_weights()
    ga_status_var = tk.StringVar(
        value=f"Current Aria weights: pos={weights.positional}, corner={weights.corner}, mob={weights.mobility}, stab={weights.stability}"
    )
    tk.Label(ga_box, textvariable=ga_status_var, font=("Segoe UI", 8), bg=BG_COLOR, fg="#263238", wraplength=380).pack(
        anchor="w", pady=(0, 6)
    )

    tune_btn = ttk.Button(ga_box, text="Run GA Weight Evolution (Quick 4 Gens)")

    def run_ga() -> None:
        tune_btn.config(state=tk.DISABLED)
        ga_status_var.set("Running Genetic Algorithm self-play evolution...")

        def worker() -> None:
            res = run_genetic_tuning(population_size=6, generations=4, search_depth=1, save=True)
            w = res.best_weights
            msg = (
                f"Done in {res.elapsed_seconds:.1f}s! Fitness={res.best_fitness:.2f} | "
                f"pos={w.positional}, corner={w.corner}, mob={w.mobility}, stab={w.stability}"
            )
            if win.winfo_exists():
                win.after(0, lambda: (ga_status_var.set(msg), tune_btn.config(state=tk.NORMAL)))

        threading.Thread(target=worker, daemon=True).start()

    tune_btn.config(command=run_ga)
    tune_btn.pack(anchor="w")

    btn_row = tk.Frame(frame, bg=BG_COLOR)
    btn_row.pack(fill=tk.X, pady=(12, 0))

    def save_and_close() -> None:
        selected_key = profile_keys[profile_labels.index(combo_var.get())]
        on_save(selected_key, color_var.get(), hints_var.get(), fol_var.get(), anim_var.get())
        win.destroy()

    ttk.Button(btn_row, text="Save", command=save_and_close).pack(side=tk.RIGHT, padx=(6, 0))
    ttk.Button(btn_row, text="Cancel", command=win.destroy).pack(side=tk.RIGHT)
    _center_dialog(win, parent, 450, 395)
    return win


def show_statistics_dialog(
    parent: tk.Misc,
    stats: GameStatistics,
    last_metrics: Optional[SearchMetrics],
    on_reset_stats: Callable[[], None],
) -> tk.Toplevel:
    """Display cumulative game statistics, last AI search telemetry, and live benchmark."""
    win, frame = _create_dialog(parent, "Statistics & AI Evaluation", "Statistics & AI Telemetry")

    summary_box = tk.LabelFrame(frame, text="Cumulative Player vs AI Stats", bg=BG_COLOR, fg=TITLE_COLOR, padx=10, pady=8)
    summary_box.pack(fill=tk.X, pady=(0, 8))
    stats_var = tk.StringVar()

    def refresh_stats_text() -> None:
        stats_var.set(
            f"Games Played: {stats.games_played}   |   Wins: {stats.wins}   "
            f"Losses: {stats.losses}   Draws: {stats.draws}   Win Rate: {stats.win_rate:.1f}%\n"
            f"Highest Score: {stats.highest_score} discs   |   Avg AI Nodes/Move: {stats.avg_nodes_per_move:.1f}   "
            f"Pruning Rate: {stats.pruning_rate:.1f}%   Avg AI Time: {stats.avg_time_ms:.1f} ms"
        )

    refresh_stats_text()
    tk.Label(summary_box, textvariable=stats_var, justify=tk.LEFT, font=("Segoe UI", 9), bg=BG_COLOR).pack(anchor="w")

    ai_box = tk.LabelFrame(frame, text="Latest AI Move Telemetry", bg=BG_COLOR, fg=TITLE_COLOR, padx=10, pady=8)
    ai_box.pack(fill=tk.X, pady=(0, 8))
    if last_metrics is not None and last_metrics.nodes_expanded > 0:
        rules_str = "; ".join(last_metrics.fol_rules[:3]) if last_metrics.fol_rules else "Standard positional"
        ai_text = (
            f"Algorithm: {last_metrics.algorithm}\n"
            f"Depth Reached: {last_metrics.completed_depth}   |   Nodes Expanded: {last_metrics.nodes_expanded}   |   "
            f"Branches Pruned: {last_metrics.pruned_branches}   |   Time: {last_metrics.elapsed_ms:.1f} ms\n"
            f"FOL Rules Triggered: {rules_str}"
        )
    else:
        ai_text = "No AI move recorded yet in this session."
    tk.Label(ai_box, text=ai_text, justify=tk.LEFT, wraplength=430, font=("Segoe UI", 9), bg=BG_COLOR).pack(anchor="w")

    bench_box = tk.LabelFrame(
        frame, text="AI Lab Benchmark: Plain Minimax vs Alpha-Beta + FOL Ordering (Depth 3)",
        bg=BG_COLOR, fg=TITLE_COLOR, padx=10, pady=8,
    )
    bench_box.pack(fill=tk.X, pady=(0, 8))
    bench_var = tk.StringVar(value="Click 'Run Comparison' to measure node expansion and Alpha-Beta pruning speedup.")
    tk.Label(bench_box, textvariable=bench_var, justify=tk.LEFT, wraplength=430, font=("Segoe UI", 9), bg=BG_COLOR).pack(
        anchor="w", pady=(0, 6)
    )
    bench_btn = ttk.Button(bench_box, text="Run Comparison")

    def run_benchmark() -> None:
        bench_btn.config(state=tk.DISABLED)
        bench_var.set("Running Depth-3 Minimax vs Alpha-Beta + FOL Ordering benchmark...")

        def worker() -> None:
            sample = ReversiBoard()
            for mv in ((2, 3), (2, 2), (3, 2), (4, 2)):
                if sample.is_valid_move(*mv):
                    sample.make_move(*mv)

            results = []
            for use_ab, use_fol in ((False, False), (True, True)):
                ai = MinimaxAlphaBetaAI(depth=3, use_alpha_beta=use_ab, use_ids=False, use_fol_ordering=use_fol, time_limit_sec=None)
                t0 = time.perf_counter()
                mv, met = ai.choose_move(sample)
                results.append((mv, met, (time.perf_counter() - t0) * 1000.0))

            (m1, met1, t1), (m2, met2, t2) = results
            reduction = (1.0 - met2.nodes_expanded / max(1, met1.nodes_expanded)) * 100.0
            report = (
                f"Plain Minimax: {met1.nodes_expanded} nodes in {t1:.1f} ms (move {ReversiBoard.format_coord(m1) if m1 else '-'})\n"
                f"Alpha-Beta + FOL: {met2.nodes_expanded} nodes in {t2:.1f} ms, {met2.pruned_branches} pruned "
                f"(move {ReversiBoard.format_coord(m2) if m2 else '-'})\n"
                f"Node Reduction: {reduction:.1f}% fewer nodes expanded!"
            )
            if win.winfo_exists():
                win.after(0, lambda: (bench_var.set(report), bench_btn.config(state=tk.NORMAL)))

        threading.Thread(target=worker, daemon=True).start()

    bench_btn.config(command=run_benchmark)
    bench_btn.pack(anchor="w")

    btn_row = tk.Frame(frame, bg=BG_COLOR)
    btn_row.pack(fill=tk.X, pady=(10, 0))

    def handle_reset() -> None:
        if messagebox.askyesno("Reset Statistics", "Reset all saved win/loss statistics?", parent=win):
            on_reset_stats()
            refresh_stats_text()

    ttk.Button(btn_row, text="Reset Stats", command=handle_reset).pack(side=tk.LEFT)
    ttk.Button(btn_row, text="Close", command=win.destroy).pack(side=tk.RIGHT)
    _center_dialog(win, parent, 490, 440)
    return win
