"""Hình học box & thống kê. Hệ chuẩn duy nhất: [xmin, ymin, xmax, ymax] trong 0–1000."""
from __future__ import annotations

import math

from .constants import ABSTAIN_REASONS, BOX_AREA_MAX, BOX_AREA_MIN, DECISIONS


def iou(box_a, box_b) -> float:
    """IoU của 2 box [xmin, ymin, xmax, ymax] (cùng hệ toạ độ).

    - Trả 0.0 nếu một trong hai box là None / rỗng / suy biến (diện tích 0).
    - Kết quả nằm trong [0, 1].
    """
    if not isinstance(box_a, (list, tuple)) or not isinstance(box_b, (list, tuple)):
        return 0.0
    if len(box_a) != 4 or len(box_b) != 4:
        return 0.0

    values = list(box_a) + list(box_b)
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in values):
        return 0.0

    try:
        a = tuple(float(v) for v in box_a)
        b = tuple(float(v) for v in box_b)
    except (TypeError, ValueError, OverflowError):
        return 0.0
    if any(not math.isfinite(v) for v in (*a, *b)):
        return 0.0

    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    if not (0 <= ax1 < ax2 <= 1000 and 0 <= ay1 < ay2 <= 1000):
        return 0.0
    if not (0 <= bx1 < bx2 <= 1000 and 0 <= by1 < by2 <= 1000):
        return 0.0

    ix1, iy1 = max(ax1, bx1), max(ay1, by1)
    ix2, iy2 = min(ax2, bx2), min(ay2, by2)
    iw, ih = max(0.0, ix2 - ix1), max(0.0, iy2 - iy1)
    inter = iw * ih
    if inter <= 0:
        return 0.0

    area_a = (ax2 - ax1) * (ay2 - ay1)
    area_b = (bx2 - bx1) * (by2 - by1)
    union = area_a + area_b - inter
    if union <= 0:
        return 0.0
    return max(0.0, min(1.0, inter / union))


def box_area_ratio(box) -> float:
    """Tỉ lệ diện tích box (0–1000) so với toàn ảnh."""
    x1, y1, x2, y2 = map(float, box)
    return max(0.0, x2 - x1) * max(0.0, y2 - y1) / 1_000_000.0


def box_errors(box) -> list[str]:
    """Danh sách lỗi của một box chuẩn 0–1000 (rỗng = hợp lệ).

    Quy tắc (theo đề, Bước 5 – quy tắc 2):
      * đúng 4 số (int/float, không phải bool, không NaN)
      * 0 <= xmin < xmax <= 1000 và 0 <= ymin < ymax <= 1000
      * BOX_AREA_MIN < area_ratio < BOX_AREA_MAX
    """
    if not isinstance(box, (list, tuple)):
        return ["box phải là list/tuple 4 số"]
    if len(box) != 4:
        return ["box phải đúng 4 số"]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in box):
        return ["box chỉ được chứa số (không bool)"]
    if any(not math.isfinite(float(v)) for v in box):
        return ["box không được chứa NaN hoặc vô cực"]

    x1, y1, x2, y2 = map(float, box)
    errs: list[str] = []
    if not (0 <= x1 < x2 <= 1000):
        errs.append("xmin/xmax không hợp lệ")
    if not (0 <= y1 < y2 <= 1000):
        errs.append("ymin/ymax không hợp lệ")
    area = box_area_ratio([x1, y1, x2, y2])
    if not (BOX_AREA_MIN < area < BOX_AREA_MAX):
        errs.append(f"diện tích box={area:.6f} không nằm trong ({BOX_AREA_MIN}, {BOX_AREA_MAX})")
    return errs


def prediction_errors(pred: dict) -> list[str]:
    """Kiểm tra schema + nhất quán abstain/box của 1 dòng prediction (rỗng = hợp lệ).

    Quy tắc 1: abstain == True  -> decision == "ABSTAIN", abstain_reason ∈ ABSTAIN_REASONS,
                                   box_norm1000 là None hoặc [].
    Quy tắc 2: abstain == False -> decision ∈ {APPROVE, REJECT}, abstain_reason là None,
                                   box_norm1000 hợp lệ theo box_errors().
    Cũng yêu cầu: image_id (str), category (str), latency_ms > 0, model_name (str).
    """
    if not isinstance(pred, dict):
        return ["prediction không phải dict"]
    errs: list[str] = []

    for key in ("image_id", "category", "model_name"):
        if not isinstance(pred.get(key), str) or not pred.get(key):
            errs.append(f"{key} phải là chuỗi không rỗng")

    latency = pred.get("latency_ms")
    if isinstance(latency, bool) or not isinstance(latency, (int, float)) \
            or math.isnan(latency) or latency <= 0:
        errs.append(f"latency_ms phải là số > 0, đang là {latency!r}")

    abstain = pred.get("abstain")
    decision = pred.get("decision")
    reason = pred.get("abstain_reason")
    box = pred.get("box_norm1000")

    if not isinstance(abstain, bool):
        # "false" (chuỗi) hay 0 không được coi là bool: không suy đoán, báo lỗi luôn.
        errs.append(f"abstain phải là bool, đang là {abstain!r}")
        return errs

    if abstain:  # Quy tắc 1
        if decision != "ABSTAIN":
            errs.append(f"abstain=true nhưng decision={decision!r} (phải là 'ABSTAIN')")
        if reason not in ABSTAIN_REASONS:
            errs.append(f"abstain_reason={reason!r} không thuộc {ABSTAIN_REASONS}")
        if not (box is None or (isinstance(box, list) and len(box) == 0)):
            errs.append("abstain=true nhưng vẫn có box_norm1000")
    else:  # Quy tắc 2
        if decision not in DECISIONS or decision == "ABSTAIN":
            errs.append(f"abstain=false nhưng decision={decision!r} (phải là APPROVE/REJECT)")
        if reason is not None:
            errs.append(f"abstain=false nhưng abstain_reason={reason!r} (phải là null)")
        if box is None or (isinstance(box, list) and len(box) == 0):
            errs.append("abstain=false nhưng thiếu box_norm1000")
        else:
            errs.extend(f"box_norm1000: {e}" for e in box_errors(box))
    return errs


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson score cho tỉ lệ k/n. n == 0 -> (0.0, 1.0)."""
    if n <= 0:
        return (0.0, 1.0)
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2 * n)) / denom
    half = z * math.sqrt(p * (1 - p) / n + z2 / (4 * n * n)) / denom
    # Kẹp về [0, 1] để khử sai số làm tròn ở hai đầu (k = 0 hoặc k = n).
    return (max(0.0, center - half), min(1.0, center + half))
