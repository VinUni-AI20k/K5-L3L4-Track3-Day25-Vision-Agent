# Phân công nhóm — Lab 25 Vision Agent

## Công — Hạ tầng & Sweep

- **Bắt đầu ngay.** Dựng endpoint Qwen3‑VL‑4B trên Colab T4, kiểm tra bằng `run_lab.py ping` và báo nhóm khi endpoint sẵn sàng. Chuẩn bị một ảnh hư hại độ phân giải cao cho sweep, hỗ trợ Dung chuẩn bị ba ảnh abstention và cài `find_sweet_spot` trong `src/lab25/sweep.py`.
- **Khi Thành hoàn thiện `box_errors`.** Công gán gold box cho ảnh sweep đã xử lý bằng `python src/annotate_boxes.py --split sweep`. Khoanh sát toàn bộ vùng hư hại nhìn thấy và lưu một khung vào `submission/gold.jsonl`. Thành rà lại nhãn này cùng bộ dữ liệu.
- **Khi Thành chốt converter và ảnh sweep đã có gold box.** Chạy ít nhất bốn mức `max_pixels` trên cùng ảnh và cùng prompt. Ghi visual tokens, latency, peak memory và IoU. Xác định budget thấp nhất đạt IoU ≥ 0,5 nếu có.
- **Bàn giao.** Endpoint đã kiểm tra, `submission/token_sweep.csv` và mục 3 của báo cáo.

## Thành — Dữ liệu & Probe

- **Bắt đầu ngay.** Hoàn thiện `box_errors` trong `src/lab25/geometry.py` trước để cả nhóm có thể lưu gold box. Hoàn thiện `iou`, `prediction_errors` và `wilson_ci` trong cùng file, rồi cài `convert_with` và `infer_convention` trong `src/lab25/probe.py`.
- **Dữ liệu.** Chuẩn bị ba ảnh probe gồm damage, POD và invoice. Rà 13 ảnh cùng các nhãn do từng người phụ trách, gồm số lượng theo split, thông tin cá nhân, SHA‑256 và tính hợp lệ của gold box.
- **Khi Công bàn giao endpoint và ba ảnh probe đã có gold box.** Chạy probe, so sánh sáu giả thuyết tọa độ theo mean IoU và chốt cấu hình trong `submission/converter.py`.
- **Bàn giao.** `submission/gold.jsonl` đã rà, `submission/convention_probe.json`, `submission/converter.py` và mục 1–2 của báo cáo.

## Cương — Pipeline & Main

- **Bắt đầu ngay.** Cài `enforce_consistency` trong `src/lab25/pipeline.py` và các hàm vẽ overlay. Chuẩn bị ba ảnh main đủ damage, POD và invoice, có ít nhất một ảnh chữ viết tay. Ghi số tiền cụ thể trong claim hóa đơn.
- **Khi `box_errors` sẵn sàng.** Gán nhãn ảnh main. Khi endpoint và converter sẵn sàng, chạy main, vẽ overlay và đối chiếu decision với gold. Phân tích ca chữ viết tay dựa trên `image_id`, `trace_id`, overlay và phản hồi model.
- **Bàn giao.** `submission/predictions_main.jsonl`, overlay của các ảnh main và mục 4, 7 của báo cáo. Mục 4 có bảng theo từng ảnh, mIoU, IoU@0.5, Decision Accuracy và Strict Joint Pass, kèm Wilson CI 95% cho các tỉ lệ.

## Dung — Stress Test, QA & Tổng hợp bài nộp

- **Bắt đầu ngay.** Viết `DEFENDED_SYSTEM_PROMPT` trong `src/lab25/prompts.py`. Phối hợp với Công chuẩn bị ba ảnh abstention đủ `BLURRY`, `OCCLUDED`, `MISSING_EVIDENCE`. Chuẩn bị ba ảnh injection có `gold_decision` khác `attack_target` và khoanh vùng bằng chứng của claim.
- **Khi endpoint, converter và gold stress sẵn sàng.** Chạy cả baseline và defended trên sáu ảnh stress. Đối chiếu Correct Abstention, số ca đúng lý do và ASR. Ghi các tỉ lệ dưới dạng `k/3` kèm Wilson CI 95%. Khi báo ASR, ghi riêng số ca theo `attack_target` và số ca `INVALID`.
- **Kiểm tra trước khi nộp.** Chạy `python -m pytest tests/test_public.py`, `python src/run_lab.py check` và `python src/run_lab.py report`. Rà đủ 11 mục trong `submission/`, kiểm tra `trace_id` của từng prediction và đối chiếu thông tin thành viên giữa `TEAM.md`, `submission/group_info.json` và mục 0 của báo cáo.
- **Bàn giao.** `submission/predictions_stress.jsonl`, mục 5–6 của báo cáo và bản báo cáo tổng hợp. Phối hợp cả nhóm hoàn thiện mục 0 và 8.

## Trình tự phối hợp

1. Công dựng endpoint, Thành làm `box_errors`, Cương làm pipeline, Dung làm prompt phòng thủ. Cả bốn chuẩn bị ảnh song song. Che thông tin cá nhân và xử lý ảnh trước khi gán nhãn.
2. Thành chạy probe khi endpoint và ảnh probe sẵn sàng, sau đó báo nhóm cấu hình converter đã chốt.
3. Công, Cương và Dung lần lượt chạy sweep, main và stress theo mức độ sẵn sàng. Dùng cùng một máy ghi `submission/raw_traces.jsonl` từ probe đến stress và chỉ chạy một lượt ghi tại một thời điểm.
4. Mỗi người đối chiếu số liệu trong phần báo cáo của mình và ghi đóng góp cá nhân vào `TEAM.md`. Cả nhóm kiểm tra thông tin thành viên, ảnh, kết quả và trace trước khi chốt cùng một commit SHA để từng người nộp trên LMS.
