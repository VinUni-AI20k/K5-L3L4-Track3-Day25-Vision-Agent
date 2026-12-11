"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = (float(v) for v in box)
    px = lambda v, m: int(round(min(max(v, 0.0), 1000.0) * m / 1000.0))  # noqa: E731
    return [px(x1, img_w), px(y1, img_h), px(x2, img_w), px(y2, img_h)]


def _font(size: int):
    for name in ("DejaVuSans-Bold.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    try:
        return ImageFont.load_default(size=size)
    except TypeError:  # Pillow < 10.1
        return ImageFont.load_default()


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(image_path) as im:
        img = ImageOps.exif_transpose(im).convert("RGB")
    w, h = img.size
    draw = ImageDraw.Draw(img)
    width = max(3, round(min(w, h) / 150))
    font = _font(max(12, round(min(w, h) / 28)))

    def box_xy(box):
        x1, y1, x2, y2 = norm1000_to_pixels(box, w, h)
        return [min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2)]

    for box, color, label in ((gold_box, GOLD_COLOR, "GOLD"), (pred_box, PRED_COLOR, "PRED")):
        if not box:
            continue
        x1, y1, x2, y2 = box_xy(box)
        draw.rectangle([x1, y1, x2, y2], outline=color, width=width)
        ty = max(0, y1 - font.size - 4)
        draw.rectangle([x1, ty, x1 + int(font.size * 0.62 * len(label)) + 8, ty + font.size + 4], fill=color)
        draw.text((x1 + 4, ty + 1), label, fill=(255, 255, 255), font=font)

    if caption:
        draw.rectangle([0, 0, w, font.size + 8], fill=(0, 0, 0))
        draw.text((4, 3), caption, fill=(255, 255, 255), font=font)

    img.save(out_path)
    return out_path
