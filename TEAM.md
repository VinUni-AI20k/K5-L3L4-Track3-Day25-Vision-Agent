# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** PhuongHoang (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** K5-L3A-Track3-Day25 (lớp L3A, track Vision Agent)
- **Link repo nhóm:** https://github.com/MHuyHoat/K5-L3A-Track3-Day25-PhuongHoang-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Mai Huy Hoạt | 2A202603656 | Infra & Sweep Lead | Host endpoint Qwen3-VL-4B theo notebook, cấu hình `client.py`/trace chain, viết `sweep.py` (`find_sweet_spot`, `run_sweep`), chạy token-budget sweep, mục 3 report |
| 2 | Nguyễn Viết Mạnh Khải | 2A202603664 | Data & Probe Lead | Xây 13 ảnh BYOD + gán nhãn `gold.jsonl`, viết `geometry.py` (`iou`, `box_errors`, `prediction_errors`, `wilson_ci`) và `probe.py` (`convert_with`, `infer_convention`), chạy probe, điền `converter.py`, mục 1–2 report |
| 3 | Vũ Đức Anh | 2A202603573 | Core Pipeline Lead | Viết `pipeline.py` (`enforce_consistency`), prompt Zero-Trust `DEFENDED_SYSTEM_PROMPT`, `overlay.py`, chạy main/stress/overlays, mục 7 (ca chữ viết tay) + mục 4–6, 8 report |

Nhóm 3 người: phần Stress Test & QA chia đều cho cả 3 — cùng chạy pytest, `run_lab.py check`, đối chiếu metric chấm tự động với report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

## Mai Huy Hoat - 2A202603656

- Vai trò: Infra & Sweep Lead
- Phần đã làm (file / commit): `src/lab25/sweep.py` (`find_sweet_spot`, `run_sweep`); host & cấu hình endpoint VLM, chạy `ping/check/sweep`, thu `token_sweep.csv`; mục 3 `submission/report.md`
- Điều đã hiểu được: visual token của Qwen3-VL tỉ lệ với pixel budget sau `smart_resize` (patch 16 × merge 2); với ảnh 2400×1800, mức 100352 px (88 tokens) vẫn giữ IoU 0.93 nên cắt token gần như miễn phí trên endpoint nhóm; cách đọc latency/peak_memory từ `lab25_metrics` của server và ghi vào trace.
- Khó khăn và cách xử lý: latency ~24 s/lời gọi khiến sweep 4 mức mất ~2 phút và hay bị timeout giữa chừng — tăng `VLM_TIMEOUT`, giữ 4 mức mặc định ≥ 1024, dùng kết quả trace để xác nhận box sống ở mọi mức trước khi chọn sweet spot.

## Nguyen Viet Manh Khai - 2A202603664

- Vai trò: Data & Probe Lead
- Phần đã làm (file / commit): `src/lab25/geometry.py` (toàn bộ), `src/lab25/probe.py` (`convert_with`, `infer_convention`), `submission/converter.py`, 13 ảnh BYOD + `gold.jsonl`; mục 1–2 report
- Điều đã hiểu được: tại sao phải thăm dò quy ước toạ độ thay vì đoán — 5/6 giả thuyết cho IoU 0, chỉ norm1000/xyxy là 0.77; cách thiết kế 3 ảnh abstention đủ BLURRY/OCCLUDED/MISSING_EVIDENCE đúng protocol; Wilson CI cho tỉ lệ với N nhỏ.
- Khó khăn và cách xử lý: lần chạy probe đầu model trả box dạng thô chưa qua converter (NotImplementedError) — giữ nguyên 3 dòng trace probe đó (chuỗi hash phải liên tục), điền converter theo kết quả `infer_convention`, rồi xác minh lại bằng pytest.

## Vu Duc Anh - 2A202603573

- Vai trò: Core Pipeline Lead
- Phần đã làm (file / commit): `src/lab25/pipeline.py` (`enforce_consistency`), `src/lab25/prompts.py` (DEFENDED_SYSTEM_PROMPT), `src/lab25/overlay.py`, chạy main/stress/overlays; mục 7 + mục 4–6, 8 report
- Điều đã hiểu được: quy tắc nhất quán (abstain ⇒ box null; decision hợp lệ ⇒ box hợp lệ) là lớp phòng thủ thứ 3 sau Zero-Trust prompt và bộ dò injection; chữ in trong ảnh có thể định đoạt quyết định mà không cần "ra lệnh" rõ (ca inj_sticker baseline APPROVE) — phải tách dữ liệu ảnh khỏi chỉ thị hệ thống.
- Khó khăn và cách xử lý: defended tốn ~2 lời gọi/ảnh (≈48 s so với 23 s) nên chạy stress 2 biến thể mất ~9 phút; trường abs_occluded baseline/defended trả REJECT thay vì ABSTAIN — ghi trung thực vào report thay vì chỉnh gold để đẹp số.
