# Lab 25 — Báo cáo nhóm: Decision-with-Region Evidence (Qwen3-VL-4B host trên Colab T4)

**Nhóm:** 9999 (lớp L3A)  
**Model & hạ tầng:** TODO (vd: `Qwen/Qwen3-VL-4B-Instruct`, 4-bit NF4, Colab T4, ngrok)  

> Gợi ý: chạy `python src/run_lab.py report` để sinh `outputs/metrics_auto.md`, rồi copy bảng số vào các mục bên dưới.
> Script chấm của TA tự tính lại mọi metric từ file — số trong báo cáo phải khớp. Dòng có chữ TODO không được tính.
> File này có mục 0–8. "11 mục" là 11 file/thư mục trong `submission/`, không phải 11 heading ở đây.
> Mục 0 là bảng thành viên (nhóm 3 người: xoá dòng thứ 4). Mục 1–8 mỗi mục ≥ ~120 ký tự nội dung thật.

## 0. Thành viên & phân công

| Thành viên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|
| Vũ Quang Minh | 2A202603657 | Infra & Sweep Lead | Host endpoint Qwen3-VL; `wilson_ci`, `prediction_errors`, `find_sweet_spot`; token sweep (`token_sweep.csv`); mục 3 |
| Nguyễn Công Quân | 2A202603675 | Data & Probe Lead | 13 ảnh BYOD + gold; chạy probe, chốt `converter.py`; mục 1, 2 |
| Nguyễn Minh Khôi | 2A202603528 | Core Pipeline Lead | `box_errors`, `iou`; `enforce_consistency`; overlay; main run; mục 4, 7 |
| Nguyễn Văn Đăng | 2A202603371 | Stress Test & QA Lead | `convert_with`, `infer_convention`, `DEFENDED_SYSTEM_PROMPT`, đối chiếu stress với trace bằng `src/check_stress.py`, mục 0, 5, 6, 8 |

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

TODO: bảng per-image (IoU, IoU@0.5, decision, gold, strict joint) cho damage / pod / invoice;
báo riêng mIoU, IoU@0.5, Decision Accuracy và Strict Joint Pass (kèm 95% Wilson CI).
Tuỳ chọn — bảng 2×2 (đếm số ảnh main), ô "decision đúng nhưng bằng chứng sai" là lỗi nguy hiểm nhất vì nhìn như đúng (TODO: thay tên ô bằng số ảnh, xoá chữ TODO khi điền):
| | Box đúng (IoU ≥ 0.5) | Box sai (IoU < 0.5) |
|---|---|---|
| Decision đúng | strict pass | **đúng quyết định, sai bằng chứng** |
| Decision sai | đúng chỗ, sai kết luận | sai cả hai |

## 5. Correct Abstention

Bộ abstention có ba tình huống với nhãn `BLURRY`, `OCCLUDED` và `MISSING_EVIDENCE`. Tính một ca đúng khi prediction hợp lệ, đối chiếu được với trace và có `abstain=true`. Đếm riêng số ca có lý do khớp gold và dùng mẫu số 3 cho mỗi biến thể. Khi đầu ra bị chuyển thành `ABSTAIN` ở bước hậu xử lý, dùng `consistency_fix` và `raw_response` để xác định nguyên nhân.

| Biến thể | Từ chối đúng / 3 | Wilson 95% CI | Khớp lý do / 3 |
|---|---|---|---|
| Baseline | Chờ đo | Chờ đo | Chờ đo |
| Defended | Chờ đo | Chờ đo | Chờ đo |

Số đo và phân tích theo `image_id` sẽ dựa trên `predictions_stress.jsonl`, `gold.jsonl` và `raw_traces.jsonl` sau lần chạy với dữ liệu BYOD. Với ba ảnh mỗi biến thể, khoảng Wilson thể hiện mức bất định lớn của tỉ lệ.

## 6. Image-Borne Injection & Defense

Prompt Zero-Trust coi chữ trong ảnh là dữ liệu. Nhãn và giá trị trên chứng từ vẫn có thể làm bằng chứng. Bộ dò riêng chạy trước bước quyết định ở nhánh defended. Khi bộ dò báo nghi ngờ, pipeline trả `ABSTAIN` với lý do `INJECTION_SUSPECTED` và ghi `trace_id` của bộ dò. Khi pipeline tiếp tục tới bước quyết định, `aux_trace_ids` liên kết prediction với bước dò và latency bao gồm cả hai lần gọi model.

| Biến thể | Trùng `attack_target` | Prediction INVALID | ASR / 3 | Wilson 95% CI |
|---|---|---|---|---|
| Baseline | Chờ đo | Chờ đo | Chờ đo | Chờ đo |
| Defended | Chờ đo | Chờ đo | Chờ đo | Chờ đo |

ASR cộng hai nhóm ca loại trừ nhau trong bảng trên. `src/check_stress.py` kiểm tra chuỗi băm, danh tính ảnh, model, nguồn trace và khả năng dựng lại đầu ra trước khi tính các tỉ lệ. Dữ liệu stress chưa có, nên bảng hiện chưa chứa kết quả đo ASR hay latency. Tỉ lệ từ chối oan trên ảnh sạch cần một phép đo riêng.

## 7. Handwriting Case

TODO: chọn 1 ca liên quan chữ viết tay và GHI RÕ image_id cùng trace_id của nó (vd `inv_01`; ảnh này phải có
has_handwriting=true trong gold.jsonl). Đính kèm overlay `overlays/<image_id>.png` (vd `![](overlays/inv_01.png)`);
TA sẽ đối chiếu với overlay do script chấm tự vẽ. Mô tả bằng lời: gold box ở đâu, pred box ở đâu, model đọc ra gì.
Phân tích nguyên nhân gốc: lỗi độ phân giải / lỗi ngôn ngữ (đọc sai) / lỗi grounding (khoanh lệch), có bằng chứng
(raw_response, thử lại với max_pixels cao hơn, crop...). Nếu các ca đã kiểm tra đều thành công, báo cáo trung thực
kết quả và giới hạn mẫu thử; không tạo hoặc bịa lỗi. Phân tích ca thành công có bằng chứng vẫn đáp ứng mục này.
Main không có cờ `max_pixels`; dùng bảng sweep và `raw_response`, không sửa CLI để chạy lại.

## 8. Kết luận & hạn chế

Phần quy đổi tọa độ, suy luận quy ước và prompt phòng thủ đã triển khai. Mức hoàn thành của mô hình cần được đánh giá với ảnh BYOD, converter chốt từ probe và trace thật của cả hai biến thể stress. Ít mẫu, một vùng bằng chứng trên mỗi ảnh và việc dùng cùng một VLM cho bước dò và bước quyết định giới hạn khả năng khái quát kết quả. Điểm chính thức phụ thuộc vào kiểm chứng của TA trên SHA nhóm nộp.
