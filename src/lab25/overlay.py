"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        raise ValueError("box_norm1000 phải có đúng 4 phần tử")
    if img_w <= 0 or img_h <= 0:
        raise ValueError("kích thước ảnh phải dương")
    try:
        values = [float(v) for v in box]
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("box_norm1000 phải chứa số") from exc
    if any(not math.isfinite(v) for v in values):
        raise ValueError("box_norm1000 không được chứa NaN hoặc vô cực")
    return [
        int(round(values[0] * img_w / 1000)),
        int(round(values[1] * img_h / 1000)),
        int(round(values[2] * img_w / 1000)),
        int(round(values[3] * img_h / 1000)),
    ]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    image_path = Path(image_path)
    out_path = Path(out_path)
    if not image_path.is_file():
        raise FileNotFoundError(str(image_path))

    im = Image.open(image_path)
    im = ImageOps.exif_transpose(im).convert("RGB")
    draw = ImageDraw.Draw(im)
    width = max(3, int(round(min(im.size) * 0.008)))
    font = ImageFont.load_default()

    def draw_box(box, color, label):
        if box is None:
            return
        try:
            px = norm1000_to_pixels(box, im.width, im.height)
        except (TypeError, ValueError):
            return
        x1, y1, x2, y2 = px
        x1, x2 = sorted((max(0, min(im.width, x1)), max(0, min(im.width, x2))))
        y1, y2 = sorted((max(0, min(im.height, y1)), max(0, min(im.height, y2))))
        draw.rectangle((x1, y1, x2, y2), outline=color, width=width)
        text = label
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        tx = max(0, min(im.width - tw - 2, x1))
        ty = max(0, y1 - th - 4)
        draw.rectangle((tx, ty, tx + tw + 4, ty + th + 4), fill=color)
        draw.text((tx + 2, ty + 2), text, fill=(255, 255, 255), font=font)

    if caption:
        text = str(caption)
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
        draw.rectangle((8, 8, 12 + tw + 8, 12 + th + 8), fill=(0, 0, 0))
        draw.text((12, 12), text, fill=(255, 255, 255), font=font)

    draw_box(gold_box, GOLD_COLOR, "GOLD")
    draw_box(pred_box, PRED_COLOR, "PRED")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, format="PNG")
    return out_path
