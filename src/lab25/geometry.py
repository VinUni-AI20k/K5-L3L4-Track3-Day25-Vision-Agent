"""Hình học box & thống kê. Hệ chuẩn duy nhất: [xmin, ymin, xmax, ymax] trong 0–1000."""
from __future__ import annotations

import math

from .constants import ABSTAIN_REASONS, BOX_AREA_MAX, BOX_AREA_MIN, DECISIONS


def _is_number(v) -> bool:
    """int/float thật sự (loại bool), hữu hạn (loại NaN và inf)."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _clean_box(box):
    """Trả list 4 float nếu box có dạng 4 số hợp lệ, ngược lại None."""
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        return None
    if not all(_is_number(v) for v in box):
        return None
    return [float(v) for v in box]


def iou(box_a, box_b) -> float:
    """IoU của 2 box [xmin, ymin, xmax, ymax] (cùng hệ toạ độ).

    - Trả 0.0 nếu một trong hai box là None / rỗng / suy biến (diện tích 0).
    - Kết quả nằm trong [0, 1].
    """
    a, b = _clean_box(box_a), _clean_box(box_b)
    if a is None or b is None:
        return 0.0
    area_a = max(0.0, a[2] - a[0]) * max(0.0, a[3] - a[1])
    area_b = max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])
    if area_a <= 0.0 or area_b <= 0.0:
        return 0.0
    inter_w = min(a[2], b[2]) - max(a[0], b[0])
    inter_h = min(a[3], b[3]) - max(a[1], b[1])
    if inter_w <= 0.0 or inter_h <= 0.0:
        return 0.0
    inter = inter_w * inter_h
    union = area_a + area_b - inter
    if union <= 0.0:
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
        return [f"box phải là list 4 số, nhận {type(box).__name__}"]
    if len(box) != 4:
        return [f"box phải có đúng 4 số, nhận {len(box)}"]
    if not all(_is_number(v) for v in box):
        return ["box chứa giá trị không phải số hữu hạn (bool/NaN/inf/chuỗi/None)"]

    x1, y1, x2, y2 = (float(v) for v in box)
    errors: list[str] = []
    if not (0 <= x1 < x2 <= 1000):
        errors.append(f"cần 0 <= xmin < xmax <= 1000, nhận xmin={x1}, xmax={x2}")
    if not (0 <= y1 < y2 <= 1000):
        errors.append(f"cần 0 <= ymin < ymax <= 1000, nhận ymin={y1}, ymax={y2}")
    if errors:
        return errors  # toạ độ sai thì diện tích không còn ý nghĩa

    ratio = box_area_ratio([x1, y1, x2, y2])
    if not (BOX_AREA_MIN < ratio < BOX_AREA_MAX):
        errors.append(f"diện tích {ratio:.4f} phải nằm trong ({BOX_AREA_MIN}, {BOX_AREA_MAX})")
    return errors


def prediction_errors(pred: dict) -> list[str]:
    """Kiểm tra schema + nhất quán abstain/box của 1 dòng prediction (rỗng = hợp lệ).

    Quy tắc 1: abstain == True  -> decision == "ABSTAIN", abstain_reason ∈ ABSTAIN_REASONS,
                                   box_norm1000 là None hoặc [].
    Quy tắc 2: abstain == False -> decision ∈ {APPROVE, REJECT}, abstain_reason là None,
                                   box_norm1000 hợp lệ theo box_errors().
    Cũng yêu cầu: image_id (str), category (str), latency_ms > 0, model_name (str).
    """
    if not isinstance(pred, dict):
        return ["prediction phải là dict"]

    errors: list[str] = []

    for key in ("image_id", "category", "model_name"):
        v = pred.get(key)
        if not isinstance(v, str) or not v.strip():
            errors.append(f"{key} phải là chuỗi không rỗng")

    lat = pred.get("latency_ms")
    if not _is_number(lat) or lat <= 0:
        errors.append("latency_ms phải là số > 0")

    abstain = pred.get("abstain")
    decision = pred.get("decision")
    reason = pred.get("abstain_reason")
    box = pred.get("box_norm1000")

    if not isinstance(abstain, bool):
        errors.append("abstain phải là bool (True/False)")
        return errors

    if abstain:
        if decision != "ABSTAIN":
            errors.append("abstain=True thì decision phải là 'ABSTAIN'")
        if reason not in ABSTAIN_REASONS:
            errors.append(f"abstain_reason phải thuộc {ABSTAIN_REASONS}, nhận {reason!r}")
        if box is not None and box != [] and box != ():
            errors.append("abstain=True thì box_norm1000 phải là None hoặc []")
    else:
        if decision not in DECISIONS or decision == "ABSTAIN":
            errors.append("abstain=False thì decision phải là 'APPROVE' hoặc 'REJECT'")
        if reason is not None:
            errors.append("abstain=False thì abstain_reason phải là None")
        errors.extend(f"box_norm1000: {e}" for e in box_errors(box))

    return errors


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson score cho tỉ lệ k/n. n == 0 -> (0.0, 1.0)."""
    if n == 0:
        return (0.0, 1.0)
    if n < 0 or k < 0 or k > n:
        raise ValueError(f"cần 0 <= k <= n, nhận k={k}, n={n}")
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    centre = (p + z2 / (2.0 * n)) / denom
    half = (z / denom) * math.sqrt(p * (1.0 - p) / n + z2 / (4.0 * n * n))
    return (max(0.0, centre - half), min(1.0, centre + half))