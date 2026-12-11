# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** Dino
- **Level/lớp:** L3B
- **Link repo nhóm:** https://github.com/trinhtuanphong123/K5-L3B-Track3-Day25-Dino-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Trịnh Tuấn Phong | 2A202603781 | Infra & Sweep Lead (trưởng nhóm) | Host Qwen3-VL-4B trên Colab T4 + ngrok; `sweep.find_sweet_spot`, chạy token sweep. Phần Stress & QA: 3 ảnh injection, `DEFENDED_SYSTEM_PROMPT`, QA cuối. Báo cáo mục 0, 3, 6, 8 |
| 2 | Lý Hà Trân Trân | 2A202603968 | Data & Probe Lead | Ảnh probe/sweep/main, che PII và gán nhãn gold cho 13 ảnh; `geometry.py` (`iou`, `prediction_errors`, `wilson_ci`); `probe.py`, chạy probe, `converter.py`. Phần Stress & QA: phân tích abstention + Wilson CI. Báo cáo mục 1, 2, 5 |
| 3 | Cung Đức Anh | 2A202603814 | Core Pipeline Lead | `geometry.box_errors`; `pipeline.enforce_consistency`; `overlay.py`; chạy main + overlays, ca chữ viết tay. Phần Stress & QA: 3 ảnh abstention, chạy stress. Báo cáo mục 4, 7 |

Nhóm 3 người: vai trò Stress Test & QA Lead được chia đều cho cả 3 thành viên như ghi trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## HoVaTen-MSSV

- Vai trò:
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:
