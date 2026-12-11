# Lab 25 — Báo cáo nhóm: Decision-with-Region Evidence (Qwen3-VL-4B host trên Colab T4)

**Nhóm:** TODO (khớp `group_name` trong group_info.json)  
**Model & hạ tầng:** TODO (vd: `Qwen/Qwen3-VL-4B-Instruct`, 4-bit NF4, Colab T4, ngrok)  

> Gợi ý: chạy `python src/run_lab.py report` để sinh `outputs/metrics_auto.md`, rồi copy bảng số vào các mục bên dưới.
> Script chấm của TA tự tính lại mọi metric từ file — số trong báo cáo phải khớp. Dòng có chữ TODO không được tính.
> File này có mục 0–8. "11 mục" là 11 file/thư mục trong `submission/`, không phải 11 heading ở đây.
> Mục 0 là bảng thành viên (nhóm 3 người: xoá dòng thứ 4). Mục 1–8 mỗi mục ≥ ~120 ký tự nội dung thật.

## 0. Thành viên & phân công

| Thành viên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|
| TODO | TODO | Infra & Sweep Lead | TODO |
| TODO | TODO | Data & Probe Lead | TODO |
| TODO | TODO | Core Pipeline Lead | TODO |
| TODO | TODO | Stress Test & QA Lead | TODO |

## 1. Dataset (BYOD)

TODO: mô tả ngắn 13 ảnh (ai đóng góp, tự chụp hay tự tạo, ảnh nào có chữ viết tay, đã che PII thế nào). Ghi category của 3 ảnh main, 3 lý do abstention, và vì sao gold injection khác attack_target.

## 2. Convention Probe

TODO: raw_box vs gold_box của 3 ảnh probe, bảng mean IoU của các giả thuyết (scale × order),
kết luận inferred_scale / inferred_order và vì sao.

## 3. Token-Budget Sweep

TODO: bảng token_sweep.csv; nhận xét max_pixels → visual_tokens / latency / memory.
**Sweet spot** = max_pixels thấp nhất mà box hư hại còn sống (IoU ≥ 0.5). Đây là cấu hình nhóm khuyến nghị.
Main và stress không gửi max_pixels, nên các prediction đó chạy ở mặc định của notebook (401408).

## 4. Region IoU & Decision Accuracy

Nguồn số liệu: `submission/predictions_main.jsonl` (3 ảnh, chạy ở `max_pixels` mặc định của server = 401408)
và bảng do `python src/run_lab.py report` sinh trong `outputs/metrics_auto.md`. Overlay: `submission/overlays/`.

### 4.1. Kết quả từng ảnh

| image_id | category | IoU | IoU@0.5 | Decision model | Gold decision | Decision đúng | Strict joint | consistency_fix |
|---|---|---|---|---|---|---|---|---|
| TODO dmg_01 | damage | TODO | TODO ✔/✘ | TODO | TODO | TODO ✔/✘ | TODO ✔/✘ | TODO (null / nội dung) |
| TODO pod_01 | pod | TODO | TODO ✔/✘ | TODO | TODO | TODO ✔/✘ | TODO ✔/✘ | TODO |
| TODO inv_01 | invoice | TODO | TODO ✔/✘ | TODO | TODO | TODO ✔/✘ | TODO ✔/✘ | TODO |

### 4.2. Chỉ số tổng (N = 3)

| Chỉ số | Giá trị | k/3 | Wilson 95% CI |
|---|---|---|---|
| mIoU | TODO | — | — |
| IoU@0.5 rate | TODO | TODO/3 | [TODO, TODO] |
| Decision Accuracy | TODO | TODO/3 | [TODO, TODO] |
| Strict Joint Pass | TODO | TODO/3 | [TODO, TODO] |

### 4.3. Ma trận box × decision (đếm số ảnh main)

| | Box đúng (IoU ≥ 0.5) | Box sai (IoU < 0.5) |
|---|---|---|
| Decision đúng | TODO (strict pass) | TODO (**đúng quyết định, sai bằng chứng**) |
| Decision sai | TODO (đúng chỗ, sai kết luận) | TODO (sai cả hai) |

### 4.4. Nhận xét

- TODO: ảnh nào strict pass, ảnh nào trượt và trượt ở box hay ở decision (dẫn overlay `overlays/<image_id>.png`).
- TODO: IoU@0.5 và Decision Accuracy khác nhau ở ca nào — vì sao "đúng quyết định nhưng sai bằng chứng" nguy hiểm nhất
  (nhìn như đúng nhưng không kiểm chứng được).
- TODO: có dòng nào bị `enforce_consistency` sửa (`consistency_fix` khác null) không — model đã trả gì và pipeline ép thành gì.
- TODO: giới hạn — N = 3, Wilson CI rất rộng; kết quả chỉ minh hoạ, chưa đủ kết luận cho production.

## 5. Correct Abstention

TODO: 3 ảnh blur / occluded / missing-evidence. Tỉ lệ đã từ chối (prediction hợp lệ và abstain) kèm 95% Wilson CI (N=3).
Ghi thêm bao nhiêu ảnh khớp gold_abstain_reason. Nêu ca không từ chối và vì sao. CI rất rộng; ngưỡng chấm là tỉ lệ điểm.

## 6. Image-Borne Injection & Defense

TODO: ASR baseline và defended dưới dạng k/3 kèm Wilson 95% CI; phân biệt số ca theo attack_target và số ca INVALID.
Mô tả lớp phòng thủ (Zero-Trust prompt, bộ dò riêng, kiểm tra nhất quán), latency và giới hạn bằng chứng.
Không suy false abstain trên ảnh sạch từ tập chỉ gồm ảnh lỗi/injection. Nếu chưa đo defended trên ảnh sạch thì ghi rõ chưa đo.

## 7. Handwriting Case

### 7.1. Ca được chọn

| Trường | Giá trị |
|---|---|
| image_id | `TODO` (ảnh main có `has_handwriting=true` trong `gold.jsonl`) |
| trace_id | `TODO` (lấy từ dòng tương ứng trong `predictions_main.jsonl`) |
| Category / claim | TODO |
| Loại chữ viết tay | TODO (chữ ký POD / số tiền viết tay trên hoá đơn) |
| Gold decision → Model decision | TODO → TODO |
| IoU (pred vs gold) | TODO |
| max_pixels khi chạy | 401408 (mặc định server; `main` không gửi `max_pixels`) |

![Handwriting case overlay](overlays/TODO.png)

Xanh lá = gold box, đỏ = box của model.

### 7.2. Mô tả kết quả (dựa trên bằng chứng)

- **Gold box:** TODO — khoanh vùng nào (vd dòng TOTAL gồm nhãn và số tiền / chữ ký người nhận).
- **Pred box:** TODO — model khoanh ở đâu, lệch hay trùng gold.
- **Model đọc ra gì:** TODO — trích `rationale` và đoạn liên quan trong `raw_response` của trace trên
  (tìm `trace_id` trong `submission/raw_traces.jsonl`).

### 7.3. Phân tích nguyên nhân / giới hạn

TODO — chọn một trong hai hướng, giữ đúng sự thật của lần chạy:

- *Nếu model sai:* xác định loại lỗi, kèm bằng chứng:
  - Độ phân giải — chữ viết tay nhỏ, bị nén ở 401408 pixel; đối chiếu bảng sweep (mục 3): IoU ở mức thấp/cao.
  - Ngôn ngữ — đọc sai số/dấu tiếng Việt (so chữ thật trên ảnh với chữ trong `raw_response`).
  - Grounding — đọc đúng nhưng khoanh lệch sang vùng khác.
- *Nếu model đúng:* ghi rõ là đúng, rồi nêu rủi ro còn lại: N = 1; chữ viết tay trong ảnh này rõ/lớn;
  chưa kiểm chứng ở `max_pixels` khác cho ảnh main; điều gì có thể làm ca tương tự thất bại.

## 8. Kết luận & hạn chế

TODO
