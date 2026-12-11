# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** NhomBaKhi (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** L3B (ghi đúng mã level/lớp do coach công bố, áp dụng cả L3 và L4)
- **Link repo nhóm:** https://github.com/lam2121/K5-L3B-Track3-Day25-NhomBaKhi-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Nguyễn Văn Lâm | 2A202604115 | Infra & Sweep Lead | Host Colab Qwen3-VL-4B (ngrok), chạy Token-Budget Sweep (`token_sweep.csv`) |
| 2 | Nguyễn Trọng Khiêm | 2A202604109 | Data & Probe Lead | Chuẩn bị 13 ảnh BYOD, gán `gold.jsonl`, viết `geometry.py`, Convention Probe (`converter.py`) |
| 3 | Nguyễn Duy Hưng | 2A202604110 | Core Pipeline Lead | Viết `enforce_consistency` & `overlay.py`, chạy `main`/`overlays`, phân tích ca chữ viết tay (mục 7) |
| 4 | Vũ Lương Duy | 2A202603945 | Stress Test & QA Lead | Viết `DEFENDED_SYSTEM_PROMPT`, chạy `stress`, tổng hợp `report.md` & QA trước nộp |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## NguyenVanLam-2A202604115

- Vai trò: Infra & Sweep Lead
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## NguyenTrongKhiem-2A202604109

- Vai trò: Data & Probe Lead
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## NguyenDuyHung-2A202604110

- Vai trò: Core Pipeline Lead
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## VuLuongDuy-2A202603945

- Vai trò: Stress Test & QA Lead
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:
