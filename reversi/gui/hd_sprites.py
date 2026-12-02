"""High-resolution anti-aliased sprite rendering using 3x supersampling with Pillow."""

from __future__ import annotations

from typing import Dict, Optional, Tuple

try:
    from PIL import Image, ImageDraw, ImageTk

    PIL_AVAILABLE = True
    RESAMPLE_LANCZOS = Image.Resampling.LANCZOS
except ImportError:
    PIL_AVAILABLE = False
    RESAMPLE_LANCZOS = None

from reversi.game import BLACK

SS = 3  # 3x supersampling factor for crisp anti-aliased edges


def _rgba(hex_color: str, alpha: int = 255) -> Tuple[int, int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


class HDSpriteCache:
    """Caches supersampled ImageTk.PhotoImage assets per rendered pixel size."""

    def __init__(self) -> None:
        self._cache: Dict[Tuple[object, ...], object] = {}

    def clear(self) -> None:
        self._cache.clear()

    def _finish(self, key: Tuple[object, ...], img: "Image.Image", size: Tuple[int, int]) -> object:
        photo = ImageTk.PhotoImage(img.resize(size, RESAMPLE_LANCZOS))
        self._cache[key] = photo
        return photo

    def get_panel(
        self,
        width: int,
        height: int,
        radius: int,
        panel_hex: str,
        border_hex: str = "#FFFFFF",
        shadow_hex: str = "#9EB3D4",
    ) -> Optional[object]:
        if not PIL_AVAILABLE or width < 20 or height < 20:
            return None
        key = ("panel", width, height, radius, panel_hex, border_hex)
        if key in self._cache:
            return self._cache[key]

        pad = max(6, int(round(width * 0.012)))
        total_w, total_h = width + pad * 2, height + pad * 2
        img = Image.new("RGBA", (total_w * SS, total_h * SS), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        r_ss, p_ss, w_ss, h_ss = radius * SS, pad * SS, width * SS, height * SS
        sh_off = max(4, int(round(pad * 0.55))) * SS
        border_w = max(3, int(round(min(width, height) * 0.0055))) * SS

        draw.rounded_rectangle(
            (p_ss + sh_off, p_ss + sh_off, p_ss + w_ss + sh_off, p_ss + h_ss + sh_off),
            radius=r_ss, fill=_rgba(shadow_hex, 190),
        )
        draw.rounded_rectangle(
            (p_ss, p_ss, p_ss + w_ss, p_ss + h_ss),
            radius=r_ss, fill=_rgba(panel_hex), outline=_rgba(border_hex), width=border_w,
        )
        return self._finish(key, img, (total_w, total_h))

    def get_disc(self, diameter: int, color: int, scale_x: float = 1.0) -> Optional[object]:
        if not PIL_AVAILABLE or diameter < 6:
            return None
        sx_q = max(0.15, round(scale_x, 2))
        key = ("disc", diameter, color, sx_q)
        if key in self._cache:
            return self._cache[key]

        box = diameter + max(3, diameter // 10) * 2
        w_ss = box * SS
        img = Image.new("RGBA", (w_ss, w_ss), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        cx = cy = w_ss / 2.0
        ry = diameter * SS / 2.0
        rx = max(2.0, ry * sx_q)
        sh_dx, sh_dy = max(2.0, diameter * 0.045 * SS), max(2.5, diameter * 0.055 * SS)

        draw.ellipse((cx - rx + sh_dx, cy - ry + sh_dy, cx + rx + sh_dx, cy + ry + sh_dy), fill=(24, 72, 102, 105))

        if color == BLACK:
            base, rim, body, glint = (16, 18, 20, 255), (4, 5, 6, 255), (34, 38, 42, 255), (76, 82, 90, 220)
        else:
            base, rim, body, glint = (208, 214, 220, 255), (128, 144, 158, 255), (245, 247, 250, 255), (255, 255, 255, 255)

        draw.ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=base, outline=rim, width=SS)
        if sx_q > 0.35:
            draw.ellipse((cx - rx * 0.85, cy - ry * 0.85, cx + rx * 0.68, cy + ry * 0.68), fill=body)
            draw.ellipse((cx - rx * 0.57, cy - ry * 0.60, cx - rx * 0.06, cy - ry * 0.14), fill=glint)

        return self._finish(key, img, (box, box))

    def get_hint_ring(self, diameter: int, highlighted: bool = False) -> Optional[object]:
        if not PIL_AVAILABLE or diameter < 6:
            return None
        key = ("ring", diameter, highlighted)
        if key in self._cache:
            return self._cache[key]

        pad = 4
        box = diameter + pad * 2
        img = Image.new("RGBA", (box * SS, box * SS), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)

        p, end = pad * SS, (pad + diameter) * SS
        color = (248, 202, 48, 240) if highlighted else (42, 118, 160, 175)
        draw.ellipse((p, p, end, end), outline=color, width=(3 if highlighted else 2) * SS)
        return self._finish(key, img, (box, box))

    def get_avatar(self, character: str, size: int) -> Optional[object]:
        if not PIL_AVAILABLE or size < 16:
            return None
        char_key = character.lower()
        key = ("avatar", char_key, size)
        if key in self._cache:
            return self._cache[key]

        box = size + max(4, size // 8) * 2
        img = Image.new("RGBA", (box * SS, box * SS), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        cx = cy = (box * SS) / 2.0
        _PIL_AVATARS.get(char_key, _pil_you)(draw, cx, cy, (size * SS) / 2.0)
        return self._finish(key, img, (box, box))


def _pil_base_head(draw: "ImageDraw.ImageDraw", cx: float, cy: float, r: float, skin: Tuple[int, int, int, int]) -> None:
    outline, w, ear_r = (42, 32, 24, 255), max(2, int(round(r * 0.065))), r * 0.22
    for side in (-1, 1):
        ex = cx + side * r * 0.79
        draw.ellipse((ex - ear_r * 0.77, cy - ear_r * 0.6, ex + ear_r * 0.77, cy + ear_r * 1.1),
                     fill=skin, outline=outline, width=w)
    draw.ellipse((cx - r * 0.78, cy - r * 0.85, cx + r * 0.78, cy + r * 0.92), fill=skin, outline=outline, width=w)


def _pil_eyes_and_smile(
    draw: "ImageDraw.ImageDraw", cx: float, cy: float, r: float,
    eye_y: float = -0.06, eye_x: float = 0.26,
    smile_w: float = 0.30, smile_y0: float = 0.20, smile_y1: float = 0.56,
    smile_color: Tuple[int, int, int, int] = (42, 29, 20, 255),
) -> None:
    er = max(2.2, r * 0.095)
    for side in (-1, 1):
        ex, ey = cx + side * r * eye_x, cy + r * eye_y
        draw.ellipse((ex - er, ey - er, ex + er, ey + er), fill=(26, 26, 28, 255))
    w = max(2, int(round(r * 0.06)))
    draw.arc((cx - r * smile_w, cy + r * smile_y0, cx + r * smile_w, cy + r * smile_y1),
             start=20, end=160, fill=smile_color, width=w)


def _pil_bill(draw: "ImageDraw.ImageDraw", cx: float, cy: float, r: float) -> None:
    _pil_base_head(draw, cx, cy, r, (216, 174, 142, 255))
    hair, out, w = (78, 53, 36, 255), (36, 22, 14, 255), max(2, int(round(r * 0.06)))
    draw.chord((cx - r * 0.86, cy - r * 1.05, cx + r * 0.04, cy - r * 0.06), start=170, end=355, fill=hair, outline=out, width=w)
    draw.chord((cx - r * 0.04, cy - r * 1.05, cx + r * 0.86, cy - r * 0.06), start=185, end=10, fill=hair, outline=out, width=w)
    draw.ellipse((cx - r * 0.70, cy - r * 0.98, cx + r * 0.70, cy - r * 0.42), fill=hair, outline=out, width=w)
    bw = max(2, int(round(r * 0.075)))
    for side in (-1, 1):
        ex, ey = cx + side * r * 0.27, cy - r * 0.27
        draw.line((ex - r * 0.16, ey, ex + r * 0.16, ey), fill=(59, 39, 25, 255), width=bw)
    draw.polygon([
        (cx - r * 0.45, cy + r * 0.42), (cx - r * 0.22, cy + r * 0.20), (cx, cy + r * 0.26),
        (cx + r * 0.22, cy + r * 0.20), (cx + r * 0.45, cy + r * 0.42), (cx + r * 0.20, cy + r * 0.45),
        (cx, cy + r * 0.36), (cx - r * 0.20, cy + r * 0.45),
    ], fill=hair, outline=out)
    _pil_eyes_and_smile(draw, cx, cy, r, eye_y=-0.10, eye_x=0.27, smile_w=0.22, smile_y0=0.38, smile_y1=0.64)


def _pil_you(draw: "ImageDraw.ImageDraw", cx: float, cy: float, r: float) -> None:
    _pil_base_head(draw, cx, cy, r, (227, 186, 150, 255))
    w = max(2, int(round(r * 0.06)))
    draw.chord((cx - r * 0.84, cy - r * 1.02, cx + r * 0.84, cy - r * 0.10),
               start=175, end=5, fill=(240, 194, 60, 255), outline=(91, 68, 17, 255), width=w)
    draw.line((cx - r * 0.36, cy - r * 0.66, cx + r * 0.36, cy - r * 0.66),
              fill=(201, 152, 27, 255), width=max(2, int(round(r * 0.05))))
    _pil_eyes_and_smile(draw, cx, cy, r, eye_y=-0.08, smile_w=0.42, smile_y0=0.14, smile_y1=0.64, smile_color=(35, 31, 32, 255))


def _pil_alex(draw: "ImageDraw.ImageDraw", cx: float, cy: float, r: float) -> None:
    _pil_base_head(draw, cx, cy, r, (236, 195, 163, 255))
    w = max(2, int(round(r * 0.06)))
    draw.polygon([
        (cx - r * 0.80, cy - r * 0.45), (cx - r * 0.55, cy - r * 1.04), (cx - r * 0.15, cy - r * 0.86),
        (cx + r * 0.18, cy - r * 1.04), (cx + r * 0.62, cy - r * 0.90), (cx + r * 0.82, cy - r * 0.42),
        (cx, cy - r * 0.48),
    ], fill=(44, 44, 52, 255), outline=(22, 22, 27, 255))
    for side in (-1, 1):
        gx, gy = cx + side * r * 0.30, cy - r * 0.08
        draw.ellipse((gx - r * 0.22, gy - r * 0.17, gx + r * 0.22, gy + r * 0.17),
                     fill=(234, 246, 255, 255), outline=(34, 34, 34, 255), width=w)
    draw.line((cx - r * 0.08, cy - r * 0.08, cx + r * 0.08, cy - r * 0.08), fill=(34, 34, 34, 255), width=w)
    _pil_eyes_and_smile(draw, cx, cy, r, eye_y=-0.08, eye_x=0.30)


def _pil_sophia(draw: "ImageDraw.ImageDraw", cx: float, cy: float, r: float) -> None:
    w = max(2, int(round(r * 0.06)))
    draw.ellipse((cx - r * 0.94, cy - r * 0.95, cx + r * 0.94, cy + r * 0.72),
                 fill=(142, 59, 46, 255), outline=(63, 25, 19, 255), width=w)
    _pil_base_head(draw, cx, cy, r, (233, 190, 160, 255))
    draw.chord((cx - r * 0.84, cy - r * 1.00, cx + r * 0.84, cy - r * 0.10),
               start=175, end=5, fill=(158, 66, 52, 255), outline=(63, 25, 19, 255), width=w)
    _pil_eyes_and_smile(draw, cx, cy, r, smile_y1=0.54, smile_color=(122, 36, 36, 255))


def _pil_aria(draw: "ImageDraw.ImageDraw", cx: float, cy: float, r: float) -> None:
    w = max(2, int(round(r * 0.06)))
    draw.ellipse((cx - r * 0.92, cy - r * 0.96, cx + r * 0.92, cy + r * 0.65),
                 fill=(36, 59, 107, 255), outline=(16, 27, 54, 255), width=w)
    _pil_base_head(draw, cx, cy, r, (229, 185, 150, 255))
    draw.chord((cx - r * 0.84, cy - r * 1.02, cx + r * 0.84, cy - r * 0.12),
               start=175, end=5, fill=(36, 59, 107, 255), outline=(16, 27, 54, 255), width=w)
    draw.arc((cx - r * 0.74, cy - r * 0.88, cx + r * 0.74, cy - r * 0.22),
             start=200, end=340, fill=(244, 196, 48, 255), width=max(3, int(round(r * 0.09))))
    _pil_eyes_and_smile(draw, cx, cy, r, smile_w=0.28, smile_y0=0.22, smile_y1=0.52)


def _pil_player2(draw: "ImageDraw.ImageDraw", cx: float, cy: float, r: float) -> None:
    _pil_base_head(draw, cx, cy, r, (223, 180, 142, 255))
    w = max(2, int(round(r * 0.06)))
    draw.chord((cx - r * 0.86, cy - r * 1.06, cx + r * 0.86, cy - r * 0.12),
               start=180, end=0, fill=(46, 109, 164, 255), outline=(20, 50, 77, 255), width=w)
    draw.rectangle((cx - r * 0.88, cy - r * 0.56, cx + r * 0.92, cy - r * 0.40),
                   fill=(31, 78, 120, 255), outline=(20, 50, 77, 255), width=w)
    _pil_eyes_and_smile(draw, cx, cy, r, smile_w=0.34, smile_y0=0.18, smile_y1=0.58, smile_color=(35, 31, 32, 255))


_PIL_AVATARS = {
    "bill": _pil_bill,
    "alex": _pil_alex,
    "sophia": _pil_sophia,
    "aria": _pil_aria,
    "player2": _pil_player2,
    "player 2": _pil_player2,
}
