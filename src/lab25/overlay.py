"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = map(float, box)
    return [round(x1 * img_w / 1000), round(y1 * img_h / 1000),
            round(x2 * img_w / 1000), round(y2 * img_h / 1000)]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    im = ImageOps.exif_transpose(Image.open(image_path)).convert("RGB")
    W, H = im.size
    draw = ImageDraw.Draw(im)
    width = max(3, round(min(W, H) / 200))          # nét dày tỉ lệ kích thước ảnh, tối thiểu 3 px
    try:
        font = ImageFont.load_default(size=max(12, round(min(W, H) / 40)))
    except TypeError:                                # Pillow cũ không nhận size
        font = ImageFont.load_default()

    # caption vẽ TRƯỚC để box và nhãn GOLD/PRED nằm đè lên, không bị che
    caption_h = 0
    if caption:
        tb = draw.textbbox((0, 0), caption, font=font)
        caption_h = tb[3] - tb[1] + 12
        draw.rectangle([0, 0, tb[2] - tb[0] + 12, caption_h], fill=(0, 0, 0))
        draw.text((6, 6 - tb[1]), caption, fill=(255, 255, 255), font=font)

    for box, color, label in ((gold_box, GOLD_COLOR, "GOLD"), (pred_box, PRED_COLOR, "PRED")):
        if box is None or len(box) != 4:
            continue
        x1, y1, x2, y2 = norm1000_to_pixels(box, W, H)
        draw.rectangle([x1, y1, x2, y2], outline=color, width=width)
        # nhãn trên nền cùng màu, chữ trắng; đặt phía trên box,
        # nếu không đủ chỗ (sát mép trên / vướng caption) thì đặt bên trong góc trên của box
        tb = draw.textbbox((0, 0), label, font=font)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        ly = y1 - th - 6
        if ly < caption_h:
            ly = max(y1 + width, caption_h)
        draw.rectangle([x1, ly, x1 + tw + 6, ly + th + 6], fill=color)
        draw.text((x1 + 3, ly + 3 - tb[1]), label, fill=(255, 255, 255), font=font)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path, "PNG")
    return out_path
