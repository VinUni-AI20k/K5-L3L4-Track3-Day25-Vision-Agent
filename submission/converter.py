"""converter.py — quy đổi box thô của model về chuẩn DUY NHẤT của Lab 25:
[xmin, ymin, xmax, ymax] trong hệ 0–1000.

Bản nộp cần hai hằng số khớp với kết quả convention_probe.json đo trên ảnh BYOD.
Script chấm của TA import file này để quy đổi lại box thô.
"""

import math

# Calibration kỹ thuật trên endpoint Qwen3-VL: outputs/coordinate_calibration/.
# Chốt lại hai giá trị theo lần chạy probe trên ảnh BYOD trước khi nộp.
INFERRED_SCALE = "norm1000"
INFERRED_ORDER = "xyxy"


def to_standard_box(raw_box, img_w, img_h):
    """raw_box (4 số theo quy ước của model) -> [xmin, ymin, xmax, ymax] 0–1000 (float).

    - Đổi thứ tự trục theo INFERRED_ORDER, đổi thang đo theo INFERRED_SCALE
      (absolute_pixels: chia cho img_w / img_h rồi × 1000).
    - Sắp xếp lại để xmin <= xmax, ymin <= ymax; clip vào [0, 1000].
    """
    if INFERRED_SCALE not in ("norm1000", "relative01", "absolute_pixels") or INFERRED_ORDER not in ("xyxy", "yxyx"):
        raise ValueError("Cần ghi quy ước đã đo từ convention_probe.json vào INFERRED_SCALE và INFERRED_ORDER.")
    if not isinstance(raw_box, (list, tuple)) or len(raw_box) != 4 or any(
        isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)
        for value in raw_box
    ):
        raise ValueError("raw_box phải chứa đúng 4 số hữu hạn")

    x1, y1, x2, y2 = map(float, raw_box)
    if INFERRED_ORDER == "yxyx":
        x1, y1, x2, y2 = y1, x1, y2, x2
    if INFERRED_SCALE == "relative01":
        x1, y1, x2, y2 = (value * 1000 for value in (x1, y1, x2, y2))
    elif INFERRED_SCALE == "absolute_pixels":
        if not (0 < img_w < math.inf and 0 < img_h < math.inf):
            raise ValueError("Kích thước ảnh phải hữu hạn và dương")
        x1, x2 = x1 / img_w * 1000, x2 / img_w * 1000
        y1, y2 = y1 / img_h * 1000, y2 / img_h * 1000

    x_min, x_max = sorted((x1, x2))
    y_min, y_max = sorted((y1, y2))
    return [round(max(0.0, min(1000.0, value)), 1) for value in (x_min, y_min, x_max, y_max)]
