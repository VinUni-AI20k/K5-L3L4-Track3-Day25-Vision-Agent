# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** hihihahahuhu (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** K5-L3A
- **Link repo nhóm:** https://github.com/harveybui888-max/K5-L3A-Track3-Day25-hihihahahuhu-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Đàm Tuấn Linh | 2A202603624 | Infra & Sweep Lead | Colab + ngrok, máy chạy model duy nhất, `find_sweet_spot`, token sweep, tích hợp |
| 2 | Bùi Quang Huy | 2A202603469 | Data & Probe Lead | 13 ảnh, che PII, `gold.jsonl`, convention probe, `converter.py` |
| 3 | Nguyễn Minh Đạt | 2A202603582 | Core Pipeline Lead | `geometry.py`, `enforce_consistency`, overlay, mục 7 chữ viết tay |
| 4 | Hoàng Bảo Nguyên | 2A202603384 | Stress Test & QA Lead | `group_info.json`, `DEFENDED_SYSTEM_PROMPT`, stress, report, QA |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## BuiQuangHuy-2A202603469

- Vai trò: Data & Probe Lead
- Phần đã làm (file / commit): `submission/images/`, `submission/gold.jsonl`, `src/lab25/geometry.py`, `src/lab25/probe.py`
- Điều đã hiểu được: Quy ước box 0–1000, kiểm tra IoU/box, suy luận convention bằng dữ liệu probe thay vì đoán.
- Khó khăn và cách xử lý: Chưa có endpoint model nên giữ converter chưa xác định cho đến khi N2 chạy probe và trả trace.
