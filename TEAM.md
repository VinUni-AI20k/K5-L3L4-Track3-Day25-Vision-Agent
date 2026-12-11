# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** LEO7
- **Level/lớp:** L3B
- **Link repo nhóm:** https://github.com/hainguyen312/K5-L3B-Track3-Day25-LEO7-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên      | MSSV        | Vai trò            | Đóng góp chính                                                                                                                                                                                                   |
| --- | -------------- | ----------- | ------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Nguyễn Đức Hải | 2A202603899 | Infra & Sweep Lead | Trưởng nhóm; host Qwen3-VL trên Colab T4 + ngrok; `sweep.find_sweet_spot`, chạy sweep → `token_sweep.csv`; (phần Stress/QA) viết `DEFENDED_SYSTEM_PROMPT`, chạy stress; report mục 0, 3, 6, 8; checklist nộp bài |
| 2   | Lê Bá Nguyên   | 2A202604100 | Data & Probe Lead  | Gom 13 ảnh BYOD, che PII, gán nhãn `gold.jsonl`; `probe.convert_with`, `probe.infer_convention`, `converter.py`, chạy probe; (phần Stress/QA) rà soát gold/ảnh/SHA; report mục 1, 2, 5                           |
| 3   | Nguyễn Long Vũ | 2A202603842 | Core Pipeline Lead | `geometry.py` (iou, box_errors, prediction_errors, wilson_ci); `enforce_consistency`, `overlay.py`; chạy main + overlays; (phần Stress/QA) chạy pytest, đối chiếu metrics; report mục 4, 7                       |

Nhóm 3 người: phần Stress Test & QA chia cho cả 3 thành viên như ghi ở cột đóng góp. `geometry.py` do Core Pipeline Lead viết ở CP1 (để `box_errors` sẵn trước khi gán gold) vì Data & Probe Lead bận chuẩn bị ảnh.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên **tự** điền mục của mình bên dưới.

## NguyenDucHai-2A202603899

- Vai trò: Infra & Sweep Lead (trưởng nhóm)
- Phần đã làm (file / commit): TODO
- Điều đã hiểu được: TODO
- Khó khăn và cách xử lý: TODO

## LeBaNguyen-2A202604100

- Vai trò: Data & Probe Lead
- Phần đã làm (file / commit): TODO
- Điều đã hiểu được: TODO
- Khó khăn và cách xử lý: TODO

## NguyenLongVu-2A202603842

- Vai trò: Core Pipeline Lead
- Phần đã làm (file / commit): TODO
- Điều đã hiểu được: TODO
- Khó khăn và cách xử lý: TODO
