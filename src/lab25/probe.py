"""Bước 3 — Convention Probe: suy ra quy ước toạ độ của model từ 3 ảnh probe có gold box."""
from __future__ import annotations

import json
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
    Kết quả: sắp xếp lại để min < max, clip vào [0, 1000], làm tròn 1 chữ số thập phân.
    """
    if scale not in SCALES:
        raise ValueError(f"scale không hợp lệ: {scale!r}")
    if order not in ORDERS:
        raise ValueError(f"order không hợp lệ: {order!r}")
    if not isinstance(raw_box, (list, tuple)) or len(raw_box) != 4:
        raise ValueError("raw_box phải có đúng 4 số")
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) for v in raw_box):
        raise ValueError("raw_box phải chứa số, không phải bool")
    values = [float(v) for v in raw_box]
    if not all(v == v and abs(v) != float("inf") for v in values):
        raise ValueError("raw_box phải chứa số hữu hạn")
    if order == "yxyx":
        y1, x1, y2, x2 = values
        values = [x1, y1, x2, y2]
    if scale == "relative01":
        values = [v * 1000 for v in values]
    elif scale == "absolute_pixels":
        if (isinstance(img_w, bool) or isinstance(img_h, bool)
                or not isinstance(img_w, (int, float)) or not isinstance(img_h, (int, float))
                or img_w <= 0 or img_h <= 0):
            raise ValueError("img_w và img_h phải là số dương")
        values = [values[0] * 1000 / img_w, values[1] * 1000 / img_h,
                  values[2] * 1000 / img_w, values[3] * 1000 / img_h]
    x1, y1, x2, y2 = values
    return [
        round(min(1000.0, max(0.0, min(x1, x2))), 1),
        round(min(1000.0, max(0.0, min(y1, y2))), 1),
        round(min(1000.0, max(0.0, max(x1, x2))), 1),
        round(min(1000.0, max(0.0, max(y1, y2))), 1),
    ]


def infer_convention(samples: list[dict]) -> dict:
    """Chọn (scale, order) cho mean IoU lớn nhất trên các mẫu probe.

    samples: [{"raw_box": [...], "gold_box_norm1000": [...], "img_w": int, "img_h": int}, ...]
             (raw_box có thể None nếu model không trả box — bỏ qua mẫu đó khi chấm giả thuyết)
    Trả về: {"inferred_scale", "inferred_order", "mean_iou", "hypotheses": [{scale, order, mean_iou}, ...]}
    Tie-break: ưu tiên thứ tự trong SCALES rồi ORDERS (norm1000/xyxy trước).
    """
    hypotheses = []
    valid_samples = [sample for sample in samples if sample.get("raw_box") is not None]
    for scale in SCALES:
        for order in ORDERS:
            scores = []
            for sample in valid_samples:
                converted = convert_with(sample["raw_box"], sample["img_w"], sample["img_h"], scale, order)
                scores.append(iou(converted, sample["gold_box_norm1000"]))
            hypotheses.append({
                "scale": scale,
                "order": order,
                "mean_iou": round(sum(scores) / len(scores), 4) if scores else 0.0,
            })
    best = max(hypotheses, key=lambda item: item["mean_iou"])
    return {
        "inferred_scale": best["scale"],
        "inferred_order": best["order"],
        "mean_iou": best["mean_iou"],
        "hypotheses": hypotheses,
    }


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
