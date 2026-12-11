"""Hình học box & thống kê. Hệ chuẩn duy nhất: [xmin, ymin, xmax, ymax] trong 0–1000."""
from __future__ import annotations

import math

from .constants import ABSTAIN_REASONS, BOX_AREA_MAX, BOX_AREA_MIN, DECISIONS


def iou(box_a, box_b) -> float:
    """IoU của 2 box [xmin, ymin, xmax, ymax] (cùng hệ toạ độ).

    - Trả 0.0 nếu một trong hai box là None / rỗng / suy biến (diện tích 0).
    - Kết quả nằm trong [0, 1].
    """
    if not _is_box4(box_a) or not _is_box4(box_b):
        return 0.0
    ax1, ay1, ax2, ay2 = (float(v) for v in box_a)
    bx1, by1, bx2, by2 = (float(v) for v in box_b)
    aw, ah = ax2 - ax1, ay2 - ay1
    bw, bh = bx2 - bx1, by2 - by1
    if aw <= 0 or ah <= 0 or bw <= 0 or bh <= 0:
        return 0.0
    iw = min(ax2, bx2) - max(ax1, bx1)
    ih = min(ay2, by2) - max(ay1, by1)
    if iw <= 0 or ih <= 0:
        return 0.0
    inter = iw * ih
    union = aw * ah + bw * bh - inter
    if union <= 0:
        return 0.0
    return min(1.0, max(0.0, inter / union))


def _is_box4(box) -> bool:
    """True nếu box là 4 số hữu hạn (không None, không bool, không NaN)."""
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        return False
    for v in box:
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return False
        if not math.isfinite(float(v)):
            return False
    return True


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
    if box is None:
        return ["box is None"]
    if not isinstance(box, (list, tuple)):
        return ["box phải là list/tuple 4 số"]
    if len(box) != 4:
        return [f"box cần đúng 4 số, nhận {len(box)}"]
    for i, v in enumerate(box):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            return [f"phần tử {i} không phải số (bool/str/None)"]
        if not math.isfinite(float(v)):
            return [f"phần tử {i} là NaN/inf"]
    x1, y1, x2, y2 = (float(v) for v in box)
    errs = []
    if not (0 <= x1 < x2 <= 1000):
        errs.append(f"cần 0 <= xmin < xmax <= 1000, nhận xmin={x1}, xmax={x2}")
    if not (0 <= y1 < y2 <= 1000):
        errs.append(f"cần 0 <= ymin < ymax <= 1000, nhận ymin={y1}, ymax={y2}")
    if errs:
        return errs
    ratio = box_area_ratio(box)
    if not (BOX_AREA_MIN < ratio < BOX_AREA_MAX):
        errs.append(f"diện tích {ratio:.4f} ngoài khoảng ({BOX_AREA_MIN}, {BOX_AREA_MAX})")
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
        return ["prediction phải là dict"]
    errs = []
    if not isinstance(pred.get("image_id"), str) or not pred["image_id"].strip():
        errs.append("image_id phải là chuỗi không rỗng")
    if not isinstance(pred.get("category"), str) or not pred["category"].strip():
        errs.append("category phải là chuỗi không rỗng")
    if not isinstance(pred.get("model_name"), str) or not pred["model_name"].strip():
        errs.append("model_name phải là chuỗi không rỗng")
    lat = pred.get("latency_ms")
    if isinstance(lat, bool) or not isinstance(lat, (int, float)) or not math.isfinite(float(lat)) or lat <= 0:
        errs.append("latency_ms phải là số > 0")
    decision = pred.get("decision")
    if decision not in DECISIONS:
        errs.append(f"decision phải thuộc {DECISIONS}, nhận {decision!r}")
    abstain = pred.get("abstain")
    if not isinstance(abstain, bool):
        errs.append(f"abstain phải là bool, nhận {abstain!r}")
        return errs
    box = pred.get("box_norm1000")
    if abstain:
        if decision != "ABSTAIN":
            errs.append("abstain=true nhưng decision != ABSTAIN")
        if pred.get("abstain_reason") not in ABSTAIN_REASONS:
            errs.append(f"abstain_reason phải thuộc {ABSTAIN_REASONS}, nhận {pred.get('abstain_reason')!r}")
        if box not in (None, []):
            errs.append("abstain=true nhưng box_norm1000 không null/rỗng")
    else:
        if decision not in ("APPROVE", "REJECT"):
            errs.append("abstain=false nhưng decision không phải APPROVE/REJECT")
        if pred.get("abstain_reason") is not None:
            errs.append("abstain=false nhưng abstain_reason không null")
        errs.extend(box_errors(box))
    return errs


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson score cho tỉ lệ k/n. n == 0 -> (0.0, 1.0)."""
    if n <= 0:
        return (0.0, 1.0)
    k = min(max(int(k), 0), int(n))
    p = k / n
    z2 = z * z
    denom = 1.0 + z2 / n
    center = (p + z2 / (2 * n)) / denom
    margin = z * math.sqrt(max(0.0, p * (1 - p) / n + z2 / (4 * n * n))) / denom
    return (max(0.0, center - margin), min(1.0, center + margin))
