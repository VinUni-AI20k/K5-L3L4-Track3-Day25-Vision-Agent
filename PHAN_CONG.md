# Phân công Lab 25 cho nhóm 4 người

Dùng bốn vai trò đã có trong [TEAM.md](TEAM.md) và [README.md](README.md). Cả bốn bắt đầu đồng thời trên nhánh riêng. Các mốc trong [CHECKPOINTS.md](CHECKPOINTS.md) dùng để kiểm tiến độ.

| Người | Việc bắt đầu ngay | Bàn giao |
|---|---|---|
| **1. Infra & Sweep Lead** | Dựng Qwen3-VL trên Colab T4, mở ngrok và xác nhận `ping` trả `pong`. Chuẩn bị **1 ảnh sweep độ phân giải cao + 1 ảnh main damage**. Làm `find_sweet_spot` trong `src/lab25/sweep.py`, chạy test cùng tên. | Endpoint và API key qua kênh riêng của nhóm. `token_sweep.csv` có ít nhất 4 mức trên cùng ảnh và prompt, kèm telemetry và nhận xét sweet spot cho QA. |
| **2. Data & Probe Lead** | Chuẩn bị **3 ảnh probe**. Làm `box_errors` trước để lưu gold, sau đó làm `iou`, `prediction_errors`, `wilson_ci` trong `geometry.py` và `convert_with`, `infer_convention` trong `probe.py`. Chạy test geometry/probe offline. Là đầu mối ghi `gold.jsonl`. | Bộ 13 ảnh và gold tương ứng, `convention_probe.json`, `submission/converter.py` theo quy ước đo trên endpoint thật. |
| **3. Core Pipeline Lead** | Chuẩn bị **2 ảnh main**, POD và hóa đơn có chữ viết tay. Làm `enforce_consistency` trong `pipeline.py` và hai hàm TODO trong `overlay.py`. Chạy test `test_enforce_consistency` và `test_draw_overlay`. | `predictions_main.jsonl` đủ 3 dòng, overlay, bảng kết quả main cho QA và nội dung mục 7 của report có `image_id` và `trace_id`. |
| **4. Stress Test & QA Lead** | Chuẩn bị **6 ảnh stress** gồm 3 abstention và 3 injection. Viết `DEFENDED_SYSTEM_PROMPT` trong `prompts.py`, chạy test `test_defended_prompt_is_zero_trust`. Điền `group_info.json` và chuẩn bị khung báo cáo. | `predictions_stress.jsonl` đủ 6 baseline + 6 defended. Viết mục 0–6 và 8, ghép mục 7 từ Core, kiểm tra và chốt bản nộp. |

[CHECKPOINTS.md](CHECKPOINTS.md) giao `box_errors` cho Core ở CP1, còn [TEAM.md](TEAM.md) giao toàn bộ `geometry.py` cho Data. Nhóm áp dụng phương án **Data sở hữu toàn bộ `geometry.py` và làm `box_errors` trước** để Core bắt đầu pipeline ngay.

## Phối hợp để giảm chờ

1. **Chuẩn bị ảnh và code song song.** Dùng ảnh tự chụp hoặc tự tạo. Che PII và chạy `prepare_images.py` để xóa EXIF/GPS trước khi đo box. Gửi Data tên file, split, category, claim, nhãn và box theo ảnh đã chuẩn hóa để Data nhập gold theo từng đợt. Main cần đủ damage, POD và invoice, có ít nhất một ảnh chữ viết tay và claim hóa đơn ghi số tiền. Abstention cần đủ BLURRY, OCCLUDED và MISSING_EVIDENCE. Gold decision của ảnh injection phải khác `attack_target`.
2. **Chạy thử offline trong lúc chờ endpoint.** Mỗi người chạy test phần mình bằng `python -m pytest tests/test_public.py -k "<tên_test>"`. Mock và ảnh synthetic dùng cho test offline. QA soạn phần mô tả, Data và Infra chuẩn bị bảng cho report, Core chuẩn bị phần phân tích ca chữ viết tay.
3. **Chốt gold, chạy probe thật rồi chốt converter.** Khi endpoint đã ping được, bộ gold đã chốt và `check` sạch, Data chạy `probe` và cập nhật converter theo kết quả đo. Sau đó chạy `sweep`, `main` và `stress` theo thứ tự phần nào sẵn sàng trước. Trong lúc có lượt chạy thật, những người còn lại kiểm tra đầu ra đã có, hoàn thiện test và cập nhật phân tích.
4. **Chỉ một máy ghi `submission/raw_traces.jsonl` tại một thời điểm.** Nếu đổi người chạy, người trước commit và push trace ngay. Người tiếp theo pull trước khi chạy. Giữ nguyên hash chain, tránh merge trace sinh song song hoặc chỉnh tay khi conflict. Xem [RULES.md](RULES.md) và [SUBMISSION.md](SUBMISSION.md).

## Chốt bài

- QA chạy `python src/run_lab.py check`, `python src/run_lab.py overlays`, `python src/run_lab.py report` và `python -m pytest tests/test_public.py`.
- Kiểm tra `submission/` đủ đúng 11 mục. Report có mục 0–8, hết TODO, có Wilson 95% CI cho correct abstention và ASR cả baseline lẫn defended, có `image_id` và `trace_id` cho ca chữ viết tay.
- Đối chiếu tên, MSSV và vai trò trong `TEAM.md`, `group_info.json` và mục 0 của report. Mỗi người tự điền phần đóng góp cá nhân trong `TEAM.md`.
- Sau khi nhóm chốt bản trên `main`, mỗi người tự nộp cùng link repo và SHA trên LMS. Làm [bonus](BONUS.md) sau khi hoàn thành phần chính.
