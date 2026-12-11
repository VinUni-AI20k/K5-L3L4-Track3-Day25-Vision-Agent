"""converter.py — quy đổi box thô của model về chuẩn DUY NHẤT của Lab 25:
[xmin, ymin, xmax, ymax] trong hệ 0–1000.

Quy ước dưới đây lấy từ KẾT QUẢ ĐO trên endpoint Qwen3-VL-4B của nhóm
(xem submission/convention_probe.json -> inferred_scale / inferred_order),
không lấy theo tài liệu.
"""

# Kết quả thăm dò trên Qwen3-VL-4B (xem convention_probe.json -> inferred_scale / inferred_order)
INFERRED_SCALE = "norm1000"  # "norm1000" | "relative01" | "absolute_pixels"
INFERRED_ORDER = "xyxy"      # "xyxy" | "yxyx"


def to_standard_box(raw_box, img_w, img_h):
    """raw_box (4 số theo quy ước của model) -> [xmin, ymin, xmax, ymax] 0–1000 (float).

    - Đổi thứ tự trục theo INFERRED_ORDER, đổi thang đo theo INFERRED_SCALE
      (absolute_pixels: chia cho img_w / img_h rồi × 1000).
    - Sắp xếp lại để xmin <= xmax, ymin <= ymax; clip vào [0, 1000].
    """
    if raw_box is None or len(raw_box) != 4:
        raise ValueError(f"raw_box cần đúng 4 số, nhận {raw_box!r}")
    a, b, c, d = (float(v) for v in raw_box)

    # 1) về thứ tự x1, y1, x2, y2
    if INFERRED_ORDER == "xyxy":
        x1, y1, x2, y2 = a, b, c, d
    elif INFERRED_ORDER == "yxyx":
        y1, x1, y2, x2 = a, b, c, d
    else:
        raise ValueError(f"INFERRED_ORDER không hợp lệ: {INFERRED_ORDER!r}")

    # 2) về thang 0–1000
    if INFERRED_SCALE == "norm1000":
        pass
    elif INFERRED_SCALE == "relative01":
        x1, y1, x2, y2 = (v * 1000.0 for v in (x1, y1, x2, y2))
    elif INFERRED_SCALE == "absolute_pixels":
        if img_w <= 0 or img_h <= 0:
            raise ValueError(f"img_w, img_h phải > 0, nhận {img_w}, {img_h}")
        x1, x2 = x1 / img_w * 1000.0, x2 / img_w * 1000.0
        y1, y2 = y1 / img_h * 1000.0, y2 / img_h * 1000.0
    else:
        raise ValueError(f"INFERRED_SCALE không hợp lệ: {INFERRED_SCALE!r}")

    # 3) sắp lại góc bị đảo, clip vào [0, 1000], làm tròn 1 chữ số như probe.convert_with
    xmin, xmax = sorted((x1, x2))
    ymin, ymax = sorted((y1, y2))
    return [round(min(1000.0, max(0.0, v)), 1) for v in (xmin, ymin, xmax, ymax)]