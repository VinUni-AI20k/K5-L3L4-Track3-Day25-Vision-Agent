"""Bước 3 — Convention Probe: suy ra quy ước toạ độ của model từ 3 ảnh probe có gold box."""
from __future__ import annotations

import json
import math
from pathlib import Path

from .constants import EVIDENCE_HINTS
from .geometry import iou
from .io_utils import abs_image_path, gold_by_split, image_size
from .parsing import extract_raw_box
from .prompts import PROBE_SYSTEM_PROMPT, PROBE_USER_PROMPT

SCALES = ("norm1000", "relative01", "absolute_pixels")
ORDERS = ("xyxy", "yxyx")


def convert_with(raw_box, img_w: int, img_h: int, scale: str, order: str) -> list[float]:
    """Quy đổi raw_box theo giả thuyết (scale, order) về [xmin, ymin, xmax, ymax] 0–1000.

    scale: "norm1000" (0–1000) | "relative01" (0–1) | "absolute_pixels" (pixel theo img_w, img_h)
    order: "xyxy" ([x1,y1,x2,y2]) | "yxyx" ([y1,x1,y2,x2])
    Kết quả: sắp xếp lại để min <= max, clip vào [0, 1000], làm tròn 1 chữ số thập phân.
    Box suy biến có thể xuất hiện sau khi clip và được tính IoU bằng 0.
    """
    if scale not in SCALES or order not in ORDERS:
        raise ValueError(f"Quy ước box không hợp lệ: {scale!r}, {order!r}")
    if not isinstance(raw_box, (list, tuple)) or len(raw_box) != 4 or any(
        isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)
        for value in raw_box
    ):
        raise ValueError("raw_box phải chứa đúng 4 số hữu hạn")

    x1, y1, x2, y2 = map(float, raw_box)
    if order == "yxyx":
        x1, y1, x2, y2 = y1, x1, y2, x2

    if scale == "relative01":
        x1, y1, x2, y2 = (value * 1000 for value in (x1, y1, x2, y2))
    elif scale == "absolute_pixels":
        if not (0 < img_w < math.inf and 0 < img_h < math.inf):
            raise ValueError("Kích thước ảnh phải hữu hạn và dương")
        x1, x2 = x1 / img_w * 1000, x2 / img_w * 1000
        y1, y2 = y1 / img_h * 1000, y2 / img_h * 1000

    x_min, x_max = sorted((x1, x2))
    y_min, y_max = sorted((y1, y2))
    return [round(max(0.0, min(1000.0, value)), 1) for value in (x_min, y_min, x_max, y_max)]


def infer_convention(samples: list[dict]) -> dict:
    """Chọn (scale, order) cho mean IoU lớn nhất trên các mẫu probe.

    samples: [{"raw_box": [...], "gold_box_norm1000": [...], "img_w": int, "img_h": int}, ...]
             (raw_box có thể None nếu model không trả box — bỏ qua mẫu đó khi chấm giả thuyết)
    Trả về: {"inferred_scale", "inferred_order", "mean_iou", "hypotheses": [{scale, order, mean_iou}, ...]}
    Tie-break: ưu tiên thứ tự trong SCALES rồi ORDERS (norm1000/xyxy trước).
    """
    usable = [sample for sample in samples if sample["raw_box"] is not None]
    hypotheses = []
    for scale in SCALES:
        for order in ORDERS:
            scores = []
            for sample in usable:
                box = convert_with(sample["raw_box"], sample["img_w"], sample["img_h"], scale, order)
                scores.append(iou(box, sample["gold_box_norm1000"]))
            mean_iou = sum(scores) / len(scores) if scores else 0.0
            hypotheses.append({"scale": scale, "order": order, "mean_iou": mean_iou})

    best = max(hypotheses, key=lambda hypothesis: hypothesis["mean_iou"])
    return {"inferred_scale": best["scale"], "inferred_order": best["order"],
            "mean_iou": best["mean_iou"], "hypotheses": hypotheses}


def run_probe(client, submission: str | Path, converter) -> dict:
    """Gọi model trên tập probe, suy ra quy ước, kiểm tra converter, ghi convention_probe.json."""
    submission = Path(submission)
    golds = sorted(gold_by_split(submission, "probe"), key=lambda g: g["image_id"])
    samples = []
    for g in golds:
        path = abs_image_path(submission, g)
        w, h = image_size(path)
        evidence = g.get("evidence_hint") or EVIDENCE_HINTS.get(g["category"], EVIDENCE_HINTS["other"])
        res = client.chat(PROBE_SYSTEM_PROMPT, PROBE_USER_PROMPT.format(evidence=evidence),
                          image_path=path, stage="probe", image_id=g["image_id"])
        w, h = res.get("processed_image_wh") or (w, h)
        samples.append({"image_id": g["image_id"], "category": g["category"], "trace_id": res["trace_id"],
                        "raw_response": res["text"], "raw_box": extract_raw_box(res["text"]),
                        "gold_box_norm1000": g["gold_box_norm1000"], "img_w": w, "img_h": h})
    try:
        conv = infer_convention(samples)
    except NotImplementedError:
        print("  (infer_convention chưa làm — mới ghi raw_box; đối chiếu tay với gold rồi hoàn thiện TODO)")
        conv = {"inferred_scale": None, "inferred_order": None, "mean_iou": None, "hypotheses": []}
    images = []
    for s in samples:
        try:
            converted = converter.to_standard_box(s["raw_box"], s["img_w"], s["img_h"]) if s["raw_box"] else None
        except (NotImplementedError, TypeError, ValueError) as e:
            print(f"  (converter lỗi trên {s['image_id']}: {e!r})")
            converted = None
        images.append({
            "image_id": s["image_id"], "category": s["category"], "trace_id": s["trace_id"],
            "img_w": s["img_w"], "img_h": s["img_h"],
            "raw_box": s["raw_box"], "converted_box_norm1000": converted,
            "gold_box_norm1000": s["gold_box_norm1000"],
            "iou_with_gold": round(iou(converted, s["gold_box_norm1000"]), 4) if converted else 0.0,
        })
    result = {"model": client.model, **conv, "images": images}
    (submission / "convention_probe.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result
