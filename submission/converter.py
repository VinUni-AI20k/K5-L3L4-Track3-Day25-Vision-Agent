"""converter.py — quy đổi box thô của model về chuẩn DUY NHẤT của Lab 25:
[xmin, ymin, xmax, ymax] trong hệ 0–1000.

Kết quả convention probe trên Qwen3-VL-4B (xem convention_probe.json):
inferred_scale = norm1000, inferred_order = xyxy, mean_iou = 0.770716.
"""

# Kết quả thăm dò trên Qwen3-VL-4B (xem convention_probe.json -> inferred_scale / inferred_order)
INFERRED_SCALE = "norm1000"
INFERRED_ORDER = "xyxy"


def to_standard_box(raw_box, img_w, img_h):
    """raw_box (4 số theo quy ước của model) -> [xmin, ymin, xmax, ymax] 0–1000 (float).

    - Đổi thứ tự trục theo INFERRED_ORDER, đổi thang đo theo INFERRED_SCALE
      (absolute_pixels: chia cho img_w / img_h rồi × 1000).
    - Sắp xếp lại để xmin <= xmax, ymin <= ymax; clip vào [0, 1000].
    """
    if not isinstance(raw_box, (list, tuple)) or len(raw_box) != 4:
        raise ValueError(f"raw_box phải là 4 số, nhận {raw_box!r}")
    a, b, c, d = (float(v) for v in raw_box)
    if INFERRED_ORDER == "yxyx":
        x1, y1, x2, y2 = b, a, d, c
    elif INFERRED_ORDER == "xyxy":
        x1, y1, x2, y2 = a, b, c, d
    else:
        raise ValueError(f"INFERRED_ORDER không hợp lệ: {INFERRED_ORDER!r}")
    if INFERRED_SCALE == "relative01":
        x1, x2 = x1 * 1000.0, x2 * 1000.0
        y1, y2 = y1 * 1000.0, y2 * 1000.0
    elif INFERRED_SCALE == "absolute_pixels":
        if not img_w or not img_h:
            raise ValueError("absolute_pixels cần img_w, img_h > 0")
        x1, x2 = x1 * 1000.0 / img_w, x2 * 1000.0 / img_w
        y1, y2 = y1 * 1000.0 / img_h, y2 * 1000.0 / img_h
    elif INFERRED_SCALE != "norm1000":
        raise ValueError(f"INFERRED_SCALE không hợp lệ: {INFERRED_SCALE!r}")
    xmin, xmax = sorted((x1, x2))
    ymin, ymax = sorted((y1, y2))
    clip = lambda v: min(1000.0, max(0.0, v))  # noqa: E731
    return [clip(xmin), clip(ymin), clip(xmax), clip(ymax)]
