"""Main Tkinter GUI for the SkyBlue Reversi AI Game."""

from __future__ import annotations

import ctypes
import sys
import threading
import tkinter as tk
from typing import Dict, List, Optional, Tuple

from reversi.ai.logic_advisor import FOLStrategicAdvisor
from reversi.ai.minimax_ai import AI_PROFILES, MinimaxAlphaBetaAI, SearchMetrics
from reversi.game import BLACK, BOARD_SIZE, EMPTY, WHITE, Move, ReversiBoard
from reversi.gui.avatars import draw_avatar
from reversi.gui.dialogs import (
    show_about_dialog,
    show_change_player_dialog,
    show_options_dialog,
    show_rules_dialog,
    show_statistics_dialog,
)
from reversi.gui.hd_sprites import HDSpriteCache
from reversi.stats import GameStatistics, load_stats, save_stats

OUTER_BG = "#C3D3ED"
SHADOW_BG = "#A3B6D6"
PANEL_SKYBLUE = "#87CEEB"
BOARD_SKYBLUE = "#5BB5E2"
BOARD_HOVER = "#74C4EC"
BOARD_GRID = "#2E7CA6"
HINT_RING = "#3283AE"
NAV_RED = "#A30B0F"
NAV_RED_HOVER = "#D11419"
TEXT_SHADOW = "#185478"
CHANGE_LINK_GOLD = "#FFE853"


def enable_high_dpi_awareness() -> None:
    """Enable native DPI awareness on Windows for crisp rendering."""
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


class ReversiApp:
    """Responsive SkyBlue Tkinter Reversi GUI with AI opponent, timer, and flip animations."""

    BASE_W = 760.0
    BASE_H = 770.0
    TURN_TIMEOUT_SECONDS = 30

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Reversi")
        self.root.configure(bg=OUTER_BG)
        self.root.resizable(True, True)
        self.root.minsize(620, 640)

        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        init_h = max(680, min(int(sh * 0.84), 980))
        init_w = max(660, min(int(init_h * (self.BASE_W / self.BASE_H)), int(sw * 0.90)))
        x, y = max(10, (sw - init_w) // 2), max(10, (sh - init_h) // 2 - 12)
        self.root.geometry(f"{init_w}x{init_h}+{x}+{y}")

        self.canvas_w, self.canvas_h = init_w, init_h
        self._is_fullscreen = False
        self._resize_after_id: Optional[str] = None

        # Game state & settings
        self.board = ReversiBoard()
        self.ai_profile_key = "bill"
        self.human_name = "You"
        self.human_color = BLACK
        self.multiplayer_mode = False
        self.show_valid_hints = True
        self.show_fol_hint = False
        self.animate_flips = True

        self.ai_engine = MinimaxAlphaBetaAI.from_profile(self.ai_profile_key)
        self.fol_advisor = FOLStrategicAdvisor()
        self.stats: GameStatistics = load_stats()
        self.last_metrics: Optional[SearchMetrics] = None

        self.ai_thinking = False
        self.game_over_recorded = False
        self.game_generation = 0
        self.turn_token = 0
        self.turn_seconds_left = self.TURN_TIMEOUT_SECONDS
        self._timer_after_id: Optional[str] = None
        self.timer_paused = False
        self.timeout_notice: Optional[str] = None
        self.hover_cell: Optional[Move] = None
        self.flipping_cells: Dict[Move, Tuple[int, float]] = {}
        self.recommended_move: Optional[Move] = None

        self.sprites = HDSpriteCache()
        self._photo_refs: List[object] = []

        self.scale = 1.0
        self.cell_size = 52
        self.board_px = self.cell_size * BOARD_SIZE
        self.board_x0 = self.board_y0 = self.board_x1 = self.board_y1 = 0.0
        self.panel_left = self.panel_top = self.panel_right = self.panel_bottom = 0.0

        self.canvas = tk.Canvas(self.root, width=init_w, height=init_h, bg=OUTER_BG, highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind("<Motion>", self._on_mouse_move)
        self.canvas.bind("<Leave>", self._on_mouse_leave)
        self.canvas.bind("<Button-1>", self._on_left_click)
        self.root.bind("<F11>", lambda _e: self.toggle_maximize_restore())
        self.root.bind("<Escape>", lambda _e: self.restore_window())

        self._recompute_layout(init_w, init_h)
        self.new_game()

    # ------------------------------------------------------------------
    # Responsive layout & window state
    # ------------------------------------------------------------------
    def _s(self, val: float) -> float:
        return val * self.scale

    def _si(self, val: float, minimum: int = 1) -> int:
        return max(minimum, int(round(val * self.scale)))

    def _font_px(self, base_pt: int, minimum: int = 8) -> int:
        return max(minimum, int(round(base_pt * self.scale)))

    def toggle_maximize_restore(self) -> None:
        """Toggle between Maximized/Fullscreen and normal window size."""
        try:
            if self.root.state() == "zoomed" or self._is_fullscreen:
                self.restore_window()
            else:
                self.root.state("zoomed")
        except tk.TclError:
            self._is_fullscreen = not self._is_fullscreen
            self.root.attributes("-fullscreen", self._is_fullscreen)
        self._redraw_all()

    def restore_window(self) -> None:
        """Restore window from Maximized/Fullscreen back to normal size."""
        if self._is_fullscreen:
            self._is_fullscreen = False
            try:
                self.root.attributes("-fullscreen", False)
            except tk.TclError:
                pass
        try:
            if self.root.state() == "zoomed":
                self.root.state("normal")
        except tk.TclError:
            pass
        self._redraw_all()

    def _on_canvas_configure(self, event: tk.Event) -> None:
        if event.width <= 1 or event.height <= 1 or (event.width == self.canvas_w and event.height == self.canvas_h):
            return
        self.canvas_w, self.canvas_h = event.width, event.height
        if self._resize_after_id is not None:
            self.root.after_cancel(self._resize_after_id)
        self._resize_after_id = self.root.after(25, self._apply_resize)

    def _apply_resize(self) -> None:
        self._resize_after_id = None
        self._recompute_layout(self.canvas_w, self.canvas_h)
        self._redraw_all()

    def _recompute_layout(self, width: int, height: int) -> None:
        self.scale = min(width / self.BASE_W, height / self.BASE_H)
        cx = width / 2.0
        cy_offset = max(0.0, (height - self.BASE_H * self.scale) / 2.0)

        panel_w, panel_h = self._s(664.0), self._s(644.0)
        self.panel_left, self.panel_right = cx - panel_w / 2.0, cx + panel_w / 2.0
        self.panel_top = cy_offset + self._s(104.0)
        self.panel_bottom = self.panel_top + panel_h

        self.cell_size = self._si(52.0, minimum=34)
        self.board_px = self.cell_size * BOARD_SIZE
        self.board_x0 = round(cx - self.board_px / 2.0)
        self.board_y0 = round(self.panel_top + self._s(94.0))
        self.board_x1 = self.board_x0 + self.board_px
        self.board_y1 = self.board_y0 + self.board_px

    # ------------------------------------------------------------------
    # Drawing helpers
    # ------------------------------------------------------------------
    def _draw_rounded_rect(
        self, x1: float, y1: float, x2: float, y2: float, r: float,
        fill: str, outline: str = "", width: float = 1, tags: str = "",
    ) -> int:
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
            x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.canvas.create_polygon(pts, smooth=True, fill=fill, outline=outline, width=width, tags=tags)

    def _draw_shadowed_text(
        self, x: float, y: float, text: str, font: Tuple[str, int, str],
        fill: str = "#FFFFFF", shadow: str = TEXT_SHADOW, tags: object = "dynamic", anchor: str = "center",
    ) -> int:
        off = max(1.0, self._s(1.2))
        self.canvas.create_text(x + off, y + off, text=text, font=font, fill=shadow, tags=tags, anchor=anchor)
        return self.canvas.create_text(x, y, text=text, font=font, fill=fill, tags=tags, anchor=anchor)

    def _redraw_all(self) -> None:
        self._photo_refs.clear()
        self.canvas.delete("all")
        self._draw_chrome()
        self._draw_timer()
        self._draw_top_opponent_bar()
        self._draw_board()
        self._draw_status_line()
        self._draw_bottom_player_bar()

    def _draw_chrome(self) -> None:
        cx = self.canvas_w / 2.0
        top_y = self.panel_top - self._s(104.0)

        title_font = ("Arial Black", self._font_px(31, 18), "bold")
        self._draw_shadowed_text(cx, top_y + self._s(40.0), "REVERSI", title_font, shadow="#95ABC9", tags="chrome")

        nav_items = [
            ("New Game", self.new_game),
            ("Rules", lambda: self._open_modal_paused(lambda: show_rules_dialog(self.root))),
            ("About", lambda: self._open_modal_paused(lambda: show_about_dialog(self.root))),
            ("Options", self._open_options),
            ("Multiplayer", self.toggle_multiplayer),
            ("Statistics", self._open_statistics),
        ]

        nav_pt = self._font_px(12, 9)
        nav_font = ("Segoe UI", nav_pt, "bold")
        hover_font = ("Segoe UI", nav_pt, "bold underline")
        sep_w = self._s(22.0)

        widths = []
        for label, _ in nav_items:
            tid = self.canvas.create_text(0, -200, text=label, font=nav_font)
            bbox = self.canvas.bbox(tid)
            self.canvas.delete(tid)
            widths.append(float(bbox[2] - bbox[0]) if bbox else len(label) * self._s(9.0))

        cursor_x = cx - (sum(widths) + sep_w * (len(nav_items) - 1)) / 2.0
        nav_y = top_y + self._s(82.0)

        for idx, ((label, cb), w) in enumerate(zip(nav_items, widths)):
            tag = f"nav_{idx}"
            tid = self.canvas.create_text(cursor_x + w / 2.0, nav_y, text=label, font=nav_font, fill=NAV_RED, tags=("chrome", tag))
            self.canvas.tag_bind(tag, "<Button-1>", lambda _e, fn=cb: fn())
            self.canvas.tag_bind(tag, "<Enter>", lambda _e, i=tid: (self.canvas.itemconfig(i, fill=NAV_RED_HOVER, font=hover_font), self.canvas.config(cursor="hand2")))
            self.canvas.tag_bind(tag, "<Leave>", lambda _e, i=tid: (self.canvas.itemconfig(i, fill=NAV_RED, font=nav_font), self.canvas.config(cursor="")))
            cursor_x += w
            if idx < len(nav_items) - 1:
                self.canvas.create_text(cursor_x + sep_w / 2.0, nav_y, text="|", font=("Segoe UI", nav_pt, "normal"), fill="#3D4A5D", tags="chrome")
                cursor_x += sep_w

        pw, ph = int(round(self.panel_right - self.panel_left)), int(round(self.panel_bottom - self.panel_top))
        pr = self._si(24.0, minimum=12)
        panel_photo = self.sprites.get_panel(pw, ph, pr, PANEL_SKYBLUE, "#FFFFFF", SHADOW_BG)
        if panel_photo is not None:
            self._photo_refs.append(panel_photo)
            pad = max(6, int(round(pw * 0.012)))
            self.canvas.create_image(self.panel_left - pad, self.panel_top - pad, image=panel_photo, anchor="nw", tags="chrome")
        else:
            self._draw_rounded_rect(self.panel_left + 4, self.panel_top + 4, self.panel_right + 4, self.panel_bottom + 4, pr, fill=SHADOW_BG, tags="chrome")
            self._draw_rounded_rect(self.panel_left, self.panel_top, self.panel_right, self.panel_bottom, pr, fill=PANEL_SKYBLUE, outline="#FFFFFF", width=3, tags="chrome")

    def _draw_timer(self) -> None:
        self.canvas.delete("timer")
        label = "Time: --" if self.board.is_game_over() else f"Time: {self.turn_seconds_left:02d}s"
        self._draw_shadowed_text(
            self.panel_left + self._s(26.0), self.panel_top + self._s(34.0),
            label, font=("Segoe UI", self._font_px(13, 9), "bold"),
            tags=("dynamic", "timer"), anchor="w",
        )

    def _draw_disc(self, cx: float, cy: float, radius: float, color: int, scale_x: float = 1.0) -> None:
        sprite = self.sprites.get_disc(max(8, int(round(radius * 2.0))), color, scale_x=scale_x)
        if sprite is not None:
            self._photo_refs.append(sprite)
            self.canvas.create_image(cx, cy, image=sprite, anchor="center", tags="dynamic")
            return
        rx, ry = max(2.0, radius * scale_x), radius
        self.canvas.create_oval(cx - rx + 1.5, cy - ry + 2.0, cx + rx + 1.5, cy + ry + 2.0, fill="#2B6787", outline="", tags="dynamic")
        fill, outline = ("#141414", "#050505") if color == BLACK else ("#F2F4F7", "#8695A3")
        self.canvas.create_oval(cx - rx, cy - ry, cx + rx, cy + ry, fill=fill, outline=outline, width=1.4, tags="dynamic")

    def _draw_player_plate(self, cx: float, cy: float, avatar: str, name: str, color: int, score: int) -> None:
        avatar_cx, badge_cx = cx - self._s(24.0), cx + self._s(28.0)
        size = self._si(46.0, 28)
        sprite = self.sprites.get_avatar(avatar, size)
        if sprite is not None:
            self._photo_refs.append(sprite)
            self.canvas.create_image(avatar_cx, cy, image=sprite, anchor="center", tags="dynamic")
        else:
            before = set(self.canvas.find_all())
            draw_avatar(self.canvas, avatar_cx, cy, avatar, size=float(size))
            for item_id in set(self.canvas.find_all()) - before:
                self.canvas.addtag_withtag("dynamic", item_id)

        self._draw_disc(badge_cx, cy, self._s(19.5), color)
        self.canvas.create_text(
            badge_cx, cy, text=str(score), font=("Segoe UI", self._font_px(13, 9), "bold"),
            fill="#FFFFFF" if color == BLACK else "#151515", tags="dynamic",
        )
        self._draw_shadowed_text(avatar_cx, cy + self._s(34.0), name, font=("Segoe UI", self._font_px(11, 8), "bold"))

    def _draw_top_opponent_bar(self) -> None:
        black_cnt, white_cnt = self.board.count_discs()
        if self.multiplayer_mode:
            opp_name, opp_avatar = "Player 2", "player2"
        else:
            prof = AI_PROFILES.get(self.ai_profile_key, AI_PROFILES["bill"])
            opp_name, opp_avatar = prof.name, prof.key
        opp_color = WHITE if self.human_color == BLACK else BLACK
        opp_score = black_cnt if opp_color == BLACK else white_cnt
        self._draw_player_plate(self.canvas_w / 2.0, self.panel_top + self._s(36.0), opp_avatar, opp_name, opp_color, opp_score)

    def _draw_board(self) -> None:
        sh = max(2.0, self._s(2.5))
        self.canvas.create_rectangle(self.board_x0 + sh, self.board_y0 + sh, self.board_x1 + sh + 1, self.board_y1 + sh + 1, fill="#4396C2", outline="", tags="dynamic")
        self.canvas.create_rectangle(self.board_x0, self.board_y0, self.board_x1, self.board_y1, fill=BOARD_SKYBLUE, outline=BOARD_GRID, width=max(1.5, self._s(2.0)), tags="dynamic")

        valid_moves = self.board.get_valid_moves()
        is_human_turn = self._is_human_turn() and not self.board.is_game_over() and not self.ai_thinking
        disc_r = self.cell_size * 0.37
        ring_d = max(10, int(round(self.cell_size * 0.68)))

        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                x0, y0 = self.board_x0 + c * self.cell_size, self.board_y0 + r * self.cell_size
                x1, y1 = x0 + self.cell_size, y0 + self.cell_size
                fill = BOARD_HOVER if (is_human_turn and self.hover_cell == (r, c) and (r, c) in valid_moves) else BOARD_SKYBLUE
                self.canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline=BOARD_GRID, width=1, tags="dynamic")

                cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
                cell_val = self.board.grid[r][c]
                if (r, c) in self.flipping_cells:
                    target_color, sx = self.flipping_cells[(r, c)]
                    self._draw_disc(cx, cy, disc_r, target_color, scale_x=sx)
                elif cell_val != EMPTY:
                    self._draw_disc(cx, cy, disc_r, cell_val)
                    if self.board.last_move == (r, c):
                        dot_r = max(2.5, self._s(3.0))
                        dot_color = "#77C9F2" if cell_val == BLACK else "#2E7CA6"
                        self.canvas.create_oval(cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r, fill=dot_color, outline="", tags="dynamic")
                elif is_human_turn and self.show_valid_hints and (r, c) in valid_moves:
                    highlighted = self.show_fol_hint and self.recommended_move == (r, c)
                    ring_sprite = self.sprites.get_hint_ring(ring_d, highlighted=highlighted)
                    if ring_sprite is not None:
                        self._photo_refs.append(ring_sprite)
                        self.canvas.create_image(cx, cy, image=ring_sprite, anchor="center", tags="dynamic")
                    else:
                        ring_r = self.cell_size * 0.34
                        self.canvas.create_oval(
                            cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r,
                            outline="#F4C430" if highlighted else HINT_RING,
                            width=2.4 if highlighted else 1.8, tags="dynamic",
                        )

    def _draw_status_line(self) -> None:
        cx, y = self.canvas_w / 2.0, self.board_y1 + self._s(22.0)
        self._draw_shadowed_text(cx, y, self._compute_status_text(), font=("Segoe UI", self._font_px(11, 8), "bold"))

        sub_text = self.timeout_notice or ""
        if not sub_text and self.show_fol_hint and self._is_human_turn() and not self.board.is_game_over():
            sub_text = self._compute_fol_hint_text()
        if sub_text:
            self._draw_shadowed_text(cx, y + self._s(19.0), sub_text, font=("Segoe UI", self._font_px(9, 7), "bold"), fill="#FFF6B3")

    def _draw_bottom_player_bar(self) -> None:
        cx, y_center = self.canvas_w / 2.0, self.board_y1 + self._s(78.0)
        black_cnt, white_cnt = self.board.count_discs()
        player_label = "Player 1" if self.multiplayer_mode else self.human_name
        player_score = black_cnt if self.human_color == BLACK else white_cnt

        # Multiplayer / Single Player toggle button
        btn_label = "Single Player" if self.multiplayer_mode else "Multiplayer"
        bx0, bx1 = cx - self._s(192.0), cx - self._s(70.0)
        by0, by1, br = y_center - self._s(14.5), y_center + self._s(14.5), self._s(6.0)
        self._draw_rounded_rect(bx0 + 1, by0 + 1, bx1 + 1, by1 + 1, br, fill="#408BB3", tags="dynamic")
        btn_bg = self._draw_rounded_rect(bx0, by0, bx1, by1, br, fill="#F1F3F5", outline="#9EB2C2", width=1.2, tags=("dynamic", "mp_btn"))
        self.canvas.create_text((bx0 + bx1) / 2.0, y_center, text=btn_label, font=("Segoe UI", self._font_px(10, 8), "bold"), fill="#222222", tags=("dynamic", "mp_btn"))
        self.canvas.tag_bind("mp_btn", "<Button-1>", lambda _e: self.toggle_multiplayer())
        self.canvas.tag_bind("mp_btn", "<Enter>", lambda _e, b=btn_bg: (self.canvas.itemconfig(b, fill="#FFFFFF"), self.canvas.config(cursor="hand2")))
        self.canvas.tag_bind("mp_btn", "<Leave>", lambda _e, b=btn_bg: (self.canvas.itemconfig(b, fill="#F1F3F5"), self.canvas.config(cursor="")))

        self._draw_player_plate(cx, y_center, "you", player_label, self.human_color, player_score)

        # "Change player..." link
        self._draw_shadowed_text(
            cx + self._s(66.0), y_center, "Change player...",
            font=("Segoe UI", self._font_px(10, 8), "bold"),
            fill=CHANGE_LINK_GOLD, tags=("dynamic", "change_link"), anchor="w",
        )
        self.canvas.tag_bind("change_link", "<Button-1>", lambda _e: self._open_change_player())
        self.canvas.tag_bind("change_link", "<Enter>", lambda _e: self.canvas.config(cursor="hand2"))
        self.canvas.tag_bind("change_link", "<Leave>", lambda _e: self.canvas.config(cursor=""))

    # ------------------------------------------------------------------
    # Game logic & interactions
    # ------------------------------------------------------------------
    def _is_human_turn(self) -> bool:
        return self.multiplayer_mode or self.board.current_player == self.human_color

    def _compute_status_text(self) -> str:
        prof = AI_PROFILES.get(self.ai_profile_key, AI_PROFILES["bill"])
        if self.board.is_game_over():
            b_cnt, w_cnt = self.board.count_discs()
            winner = self.board.get_winner()
            if winner is None:
                return f"Game Over — Draw! ({b_cnt} to {w_cnt})"
            hi, lo = max(b_cnt, w_cnt), min(b_cnt, w_cnt)
            if self.multiplayer_mode:
                who = "Player 1" if winner == self.human_color else "Player 2"
                return f"Game Over — {who} wins! ({hi} to {lo})"
            if winner == self.human_color:
                return f"Game Over — {self.human_name} win! ({hi} to {lo})"
            return f"Game Over — {prof.name} wins! ({hi} to {lo})"

        if self.multiplayer_mode:
            who = "Player 1" if self.board.current_player == self.human_color else "Player 2"
            color_lbl = "Black" if self.board.current_player == BLACK else "White"
            return f"{who}'s turn ({color_lbl})."
        if self.ai_thinking or self.board.current_player != self.human_color:
            return f"{prof.name} is thinking..."
        return "Your turn."

    def _compute_fol_hint_text(self) -> str:
        ranked = self.fol_advisor.rank_moves(self.board)
        if not ranked:
            self.recommended_move = None
            return ""
        self.recommended_move = ranked[0].move
        return f"FOL Hint -> {ranked[0].summary}"

    def _cell_from_xy(self, x: float, y: float) -> Optional[Move]:
        if not (self.board_x0 <= x < self.board_x1 and self.board_y0 <= y < self.board_y1):
            return None
        row = int((y - self.board_y0) // self.cell_size)
        col = int((x - self.board_x0) // self.cell_size)
        return (row, col) if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE else None

    def _on_mouse_move(self, event: tk.Event) -> None:
        cell = self._cell_from_xy(event.x, event.y)
        if cell != self.hover_cell:
            self.hover_cell = cell
            if self._is_human_turn() and not self.board.is_game_over():
                self._redraw_all()

    def _on_mouse_leave(self, _event: tk.Event) -> None:
        if self.hover_cell is not None:
            self.hover_cell = None
            self._redraw_all()

    def _on_left_click(self, event: tk.Event) -> None:
        if self.ai_thinking or self.board.is_game_over() or not self._is_human_turn():
            return
        cell = self._cell_from_xy(event.x, event.y)
        if cell is None or not self.board.is_valid_move(*cell):
            return
        self.timeout_notice = None
        self._cancel_turn_timer()
        self._apply_move_with_animation(*cell)

    def _cancel_turn_timer(self) -> None:
        if self._timer_after_id is not None:
            try:
                self.root.after_cancel(self._timer_after_id)
            except tk.TclError:
                pass
            self._timer_after_id = None

    def _start_turn_timer(self) -> None:
        self._cancel_turn_timer()
        self.turn_token += 1
        self.turn_seconds_left = self.TURN_TIMEOUT_SECONDS
        self._draw_timer()
        if not self.board.is_game_over():
            gen, token = self.game_generation, self.turn_token
            self._timer_after_id = self.root.after(1000, lambda: self._tick_turn_timer(gen, token))

    def _tick_turn_timer(self, gen: int, token: int) -> None:
        self._timer_after_id = None
        if gen != self.game_generation or token != self.turn_token or self.board.is_game_over():
            return
        if self.timer_paused or self.flipping_cells:
            self._timer_after_id = self.root.after(400, lambda: self._tick_turn_timer(gen, token))
            return

        self.turn_seconds_left = max(0, self.turn_seconds_left - 1)
        self._draw_timer()
        if self.turn_seconds_left > 0:
            self._timer_after_id = self.root.after(1000, lambda: self._tick_turn_timer(gen, token))
        else:
            self._handle_turn_timeout(gen, token)

    def _handle_turn_timeout(self, gen: int, token: int) -> None:
        if gen != self.game_generation or token != self.turn_token or self.board.is_game_over():
            return
        self.turn_token += 1
        self.ai_thinking = False
        worst_move, metrics = self.ai_engine.choose_worst_move(self.board, self.board.current_player)
        if worst_move is None:
            self._redraw_all()
            return
        self.timeout_notice = f"Time's up! Worst move ({ReversiBoard.format_coord(worst_move)}) auto-played."
        self.last_metrics = metrics
        self._apply_move_with_animation(*worst_move)

    def _apply_move_with_animation(self, row: int, col: int) -> None:
        result = self.board.make_move(row, col)
        self.recommended_move = None
        if self.animate_flips and result.flipped:
            self._run_flip_frames(result.flipped, result.player, step=0, gen=self.game_generation, on_done=self._after_move)
        else:
            self._redraw_all()
            self._after_move()

    def _run_flip_frames(self, flipped: List[Move], target_color: int, step: int, gen: int, on_done) -> None:
        if gen != self.game_generation:
            self.flipping_cells.clear()
            return
        scales = (0.72, 0.35, 0.15, 0.45, 0.80)
        if step >= len(scales):
            self.flipping_cells.clear()
            self._redraw_all()
            on_done()
            return
        display_color = -target_color if step < 2 else target_color
        self.flipping_cells = {pos: (display_color, scales[step]) for pos in flipped}
        self._redraw_all()
        self.root.after(28, lambda: self._run_flip_frames(flipped, target_color, step + 1, gen, on_done))

    def _after_move(self) -> None:
        if self.board.is_game_over():
            self._cancel_turn_timer()
            self._record_game_completion()
            self._redraw_all()
            return
        if not self.multiplayer_mode and self.board.current_player != self.human_color:
            self._start_turn_timer()
            self._schedule_ai_turn()
        else:
            self._redraw_all()
            self._start_turn_timer()

    def _schedule_ai_turn(self) -> None:
        self.ai_thinking = True
        self._redraw_all()
        gen, token, snapshot = self.game_generation, self.turn_token, self.board.clone()

        def worker() -> None:
            move, metrics = self.ai_engine.choose_move(snapshot, snapshot.current_player)
            self.root.after(240, lambda: self._finish_ai_turn(gen, token, move, metrics))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_ai_turn(self, gen: int, token: int, move: Optional[Move], metrics: SearchMetrics) -> None:
        if gen != self.game_generation or token != self.turn_token:
            return
        self.ai_thinking = False
        self._cancel_turn_timer()
        self.last_metrics = metrics
        if metrics.nodes_expanded > 0:
            self.stats.record_ai_move(metrics.nodes_expanded, metrics.pruned_branches, metrics.elapsed_ms)
            save_stats(self.stats)
        if move is None:
            self._redraw_all()
        else:
            self._apply_move_with_animation(*move)

    def _record_game_completion(self) -> None:
        if self.game_over_recorded or self.multiplayer_mode:
            return
        self.game_over_recorded = True
        b_cnt, w_cnt = self.board.count_discs()
        human_score, ai_score = (b_cnt, w_cnt) if self.human_color == BLACK else (w_cnt, b_cnt)
        self.stats.record_game_result(human_score, ai_score)
        save_stats(self.stats)

    # ------------------------------------------------------------------
    # Commands & dialogs
    # ------------------------------------------------------------------
    def new_game(self) -> None:
        """Reset board and start a fresh match."""
        self._cancel_turn_timer()
        self.game_generation += 1
        self.turn_token += 1
        self.turn_seconds_left = self.TURN_TIMEOUT_SECONDS
        self.ai_thinking = False
        self.game_over_recorded = False
        self.timeout_notice = None
        self.flipping_cells.clear()
        self.recommended_move = None
        self.board = ReversiBoard()
        self._redraw_all()
        if not self.multiplayer_mode and self.board.current_player != self.human_color:
            self._schedule_ai_turn()

    def toggle_multiplayer(self) -> None:
        """Switch between Single Player (vs AI) and Local 2-Player Multiplayer."""
        self.multiplayer_mode = not self.multiplayer_mode
        self.new_game()

    def _open_modal_paused(self, opener) -> None:
        self.timer_paused = True
        self.root.wait_window(opener())
        self.timer_paused = False

    def _open_change_player(self) -> None:
        def apply_player(profile_key: str, player_name: str, color: int) -> None:
            restart_needed = color != self.human_color
            self.ai_profile_key, self.human_name, self.human_color = profile_key, player_name, color
            self.ai_engine = MinimaxAlphaBetaAI.from_profile(profile_key)
            self.multiplayer_mode = False
            self.new_game() if restart_needed else self._redraw_all()

        self._open_modal_paused(lambda: show_change_player_dialog(
            self.root, self.ai_profile_key, self.human_name, self.human_color, apply_player
        ))

    def _open_options(self) -> None:
        def save_opts(profile_key: str, color: int, show_hints: bool, show_fol_hint: bool, animate_flips: bool) -> None:
            restart_needed = color != self.human_color
            self.ai_profile_key, self.human_color = profile_key, color
            self.show_valid_hints, self.show_fol_hint, self.animate_flips = show_hints, show_fol_hint, animate_flips
            self.ai_engine = MinimaxAlphaBetaAI.from_profile(profile_key)
            self.new_game() if restart_needed else self._redraw_all()

        self._open_modal_paused(lambda: show_options_dialog(
            self.root, self.ai_profile_key, self.human_color,
            self.show_valid_hints, self.show_fol_hint, self.animate_flips, save_opts,
        ))

    def _open_statistics(self) -> None:
        def reset_stats() -> None:
            self.stats = GameStatistics()
            save_stats(self.stats)

        self._open_modal_paused(lambda: show_statistics_dialog(self.root, self.stats, self.last_metrics, reset_stats))


def launch_gui() -> None:
    """Enable Windows DPI awareness, create Tk root, and run the Reversi event loop."""
    enable_high_dpi_awareness()
    root = tk.Tk()
    ReversiApp(root)
    root.mainloop()
