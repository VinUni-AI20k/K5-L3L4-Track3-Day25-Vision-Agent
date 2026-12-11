"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    x1, y1, x2, y2 = map(float, box)
    return [round(x1 / 1000 * img_w), round(y1 / 1000 * img_h),
            round(x2 / 1000 * img_w), round(y2 / 1000 * img_h)]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    img = ImageOps.exif_transpose(Image.open(image_path)).convert("RGB")
    w, h = img.size
    draw = ImageDraw.Draw(img)
    width = max(3, round(min(w, h) / 200))
    try:
        font = ImageFont.load_default(size=max(12, round(min(w, h) / 30)))
    except TypeError:  # Pillow < 10.1
        font = ImageFont.load_default()

    for box, color, label in ((gold_box, GOLD_COLOR, "GOLD"), (pred_box, PRED_COLOR, "PRED")):
        if not box:
            continue
        x1, y1, x2, y2 = norm1000_to_pixels(box, w, h)
        draw.rectangle([x1, y1, x2, y2], outline=color, width=width)
        label_h = draw.textbbox((0, 0), label, font=font)[3]
        # GOLD ghi phía trên box, PRED ghi phía dưới để hai nhãn không chồng nhau
        if label == "GOLD":
            ty = max(0, y1 - width - label_h)
        else:
            ty = min(h - label_h, y2 + width)
        draw.text((x1 + width, ty), label, fill=color, font=font)

    if caption:
        bbox = draw.textbbox((0, 0), caption, font=font)
        pad = 4
        draw.rectangle([0, 0, bbox[2] + 2 * pad, bbox[3] + 2 * pad], fill=(0, 0, 0))
        draw.text((pad, pad), caption, fill=(255, 255, 255), font=font)

    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, format="PNG")
    return out_path
