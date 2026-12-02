"""Vector-drawn cartoon player avatars on a Tkinter Canvas."""

from __future__ import annotations

import tkinter as tk


def draw_avatar(canvas: tk.Canvas, cx: float, cy: float, character: str, size: float = 46.0) -> None:
    """Draw a cartoon head avatar centered at (cx, cy) inside `canvas`."""
    drawer = _AVATAR_DRAWERS.get(character.lower(), _draw_you)
    drawer(canvas, cx, cy, size / 2.0)


def _draw_base_head(canvas: tk.Canvas, cx: float, cy: float, r: float, skin: str) -> None:
    ear_r = r * 0.22
    for side in (-1, 1):
        ex = cx + side * r * 0.79
        canvas.create_oval(
            ex - ear_r * 0.77, cy - ear_r * 0.6, ex + ear_r * 0.77, cy + ear_r * 1.1,
            fill=skin, outline="#2A2018", width=1.4,
        )
    canvas.create_oval(
        cx - r * 0.78, cy - r * 0.85, cx + r * 0.78, cy + r * 0.92,
        fill=skin, outline="#2A2018", width=1.6,
    )


def _draw_eyes(canvas: tk.Canvas, cx: float, cy: float, r: float, y_off: float = -0.06, x_off: float = 0.26) -> None:
    for side in (-1, 1):
        ex, ey = cx + side * r * x_off, cy + r * y_off
        canvas.create_oval(ex - 2.3, ey - 2.3, ex + 2.3, ey + 2.3, fill="#1E1E1E", outline="")


def _draw_smile(
    canvas: tk.Canvas, cx: float, cy: float, r: float,
    half_w: float = 0.30, y0: float = 0.20, y1: float = 0.56, color: str = "#2A1D14",
) -> None:
    canvas.create_arc(
        cx - r * half_w, cy + r * y0, cx + r * half_w, cy + r * y1,
        start=200, extent=140, style=tk.ARC, outline=color, width=1.7,
    )


def _draw_bill(canvas: tk.Canvas, cx: float, cy: float, r: float) -> None:
    _draw_base_head(canvas, cx, cy, r, skin="#D8AE8E")
    hair, outline = "#4E3524", "#24160E"
    canvas.create_arc(cx - r * 0.88, cy - r * 1.05, cx + r * 0.05, cy - r * 0.05,
                      start=15, extent=185, fill=hair, outline=outline, width=1.4)
    canvas.create_arc(cx - r * 0.05, cy - r * 1.05, cx + r * 0.88, cy - r * 0.05,
                      start=-20, extent=185, fill=hair, outline=outline, width=1.4)
    canvas.create_oval(cx - r * 0.72, cy - r * 1.02, cx + r * 0.72, cy - r * 0.42,
                       fill=hair, outline=outline, width=1.2)
    _draw_eyes(canvas, cx, cy, r, y_off=-0.10, x_off=0.28)
    for side in (-1, 1):
        ex, ey = cx + side * r * 0.28, cy - r * 0.10
        canvas.create_line(ex - r * 0.16, ey - r * 0.18, ex + r * 0.16, ey - r * 0.16,
                           fill="#3B2719", width=2.0, capstyle=tk.ROUND)
    canvas.create_polygon(
        cx - r * 0.44, cy + r * 0.42, cx - r * 0.22, cy + r * 0.20, cx, cy + r * 0.26,
        cx + r * 0.22, cy + r * 0.20, cx + r * 0.44, cy + r * 0.42, cx + r * 0.20, cy + r * 0.44,
        cx, cy + r * 0.36, cx - r * 0.20, cy + r * 0.44,
        smooth=True, fill=hair, outline=outline, width=1.2,
    )
    _draw_smile(canvas, cx, cy, r, half_w=0.22, y0=0.42, y1=0.64)


def _draw_you(canvas: tk.Canvas, cx: float, cy: float, r: float) -> None:
    _draw_base_head(canvas, cx, cy, r, skin="#E3BA96")
    canvas.create_arc(cx - r * 0.85, cy - r * 1.04, cx + r * 0.85, cy - r * 0.08,
                      start=-10, extent=200, fill="#F0C23C", outline="#5B4411", width=1.4)
    canvas.create_line(cx - r * 0.38, cy - r * 0.68, cx + r * 0.36, cy - r * 0.68, fill="#C9981B", width=1.4)
    _draw_eyes(canvas, cx, cy, r, y_off=-0.08)
    _draw_smile(canvas, cx, cy, r, half_w=0.42, y0=0.14, y1=0.64, color="#231F20")


def _draw_alex(canvas: tk.Canvas, cx: float, cy: float, r: float) -> None:
    _draw_base_head(canvas, cx, cy, r, skin="#ECC3A3")
    canvas.create_polygon(
        cx - r * 0.80, cy - r * 0.45, cx - r * 0.55, cy - r * 1.05, cx - r * 0.15, cy - r * 0.88,
        cx + r * 0.18, cy - r * 1.06, cx + r * 0.62, cy - r * 0.92, cx + r * 0.82, cy - r * 0.42,
        cx, cy - r * 0.48, fill="#2C2C34", outline="#16161B", width=1.3,
    )
    for side in (-1, 1):
        gx, gy = cx + side * r * 0.30, cy - r * 0.08
        canvas.create_oval(gx - r * 0.22, gy - r * 0.17, gx + r * 0.22, gy + r * 0.17,
                           fill="#EAF6FF", outline="#222222", width=1.6)
    canvas.create_line(cx - r * 0.08, cy - r * 0.08, cx + r * 0.08, cy - r * 0.08, fill="#222222", width=1.6)
    _draw_eyes(canvas, cx, cy, r, y_off=-0.08, x_off=0.30)
    _draw_smile(canvas, cx, cy, r)


def _draw_sophia(canvas: tk.Canvas, cx: float, cy: float, r: float) -> None:
    canvas.create_oval(cx - r * 0.94, cy - r * 0.95, cx + r * 0.94, cy + r * 0.72,
                       fill="#8E3B2E", outline="#3F1913", width=1.4)
    _draw_base_head(canvas, cx, cy, r, skin="#E9BEA0")
    canvas.create_arc(cx - r * 0.84, cy - r * 1.00, cx + r * 0.84, cy - r * 0.10,
                      start=-10, extent=200, fill="#9E4234", outline="#3F1913", width=1.3)
    _draw_eyes(canvas, cx, cy, r)
    _draw_smile(canvas, cx, cy, r, y1=0.54, color="#7A2424")


def _draw_aria(canvas: tk.Canvas, cx: float, cy: float, r: float) -> None:
    canvas.create_oval(cx - r * 0.92, cy - r * 0.96, cx + r * 0.92, cy + r * 0.65,
                       fill="#243B6B", outline="#101B36", width=1.4)
    _draw_base_head(canvas, cx, cy, r, skin="#E5B996")
    canvas.create_arc(cx - r * 0.84, cy - r * 1.02, cx + r * 0.84, cy - r * 0.12,
                      start=-10, extent=200, fill="#243B6B", outline="#101B36", width=1.3)
    canvas.create_arc(cx - r * 0.74, cy - r * 0.88, cx + r * 0.74, cy - r * 0.22,
                      start=20, extent=140, style=tk.ARC, outline="#F4C430", width=2.4)
    _draw_eyes(canvas, cx, cy, r)
    _draw_smile(canvas, cx, cy, r, half_w=0.28, y0=0.22, y1=0.52)


def _draw_player2(canvas: tk.Canvas, cx: float, cy: float, r: float) -> None:
    _draw_base_head(canvas, cx, cy, r, skin="#DFB48E")
    canvas.create_arc(cx - r * 0.86, cy - r * 1.06, cx + r * 0.86, cy - r * 0.12,
                      start=0, extent=180, fill="#2E6DA4", outline="#14324D", width=1.4)
    canvas.create_rectangle(cx - r * 0.88, cy - r * 0.56, cx + r * 0.92, cy - r * 0.40,
                            fill="#1F4E78", outline="#14324D", width=1.2)
    _draw_eyes(canvas, cx, cy, r)
    _draw_smile(canvas, cx, cy, r, half_w=0.34, y0=0.18, y1=0.58, color="#231F20")


_AVATAR_DRAWERS = {
    "bill": _draw_bill,
    "alex": _draw_alex,
    "sophia": _draw_sophia,
    "aria": _draw_aria,
    "player2": _draw_player2,
    "player 2": _draw_player2,
}
