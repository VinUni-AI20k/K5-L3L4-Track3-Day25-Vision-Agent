# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** NhomMBKT (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** L3A (ghi đúng mã level/lớp do coach công bố, áp dụng cả L3 và L4)
- **Link repo nhóm:** https://github.com/tiepnnk01-10/K5-L3A-Track3-Day25-NhomMBKT-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Nguyễn Võ Thái Bảo | 2A202603638 | Infra & Sweep Lead | Host Qwen3-VL-4B bằng `src/Colab_Host_Qwen3_VL_4B_T4.ipynb`, chia sẻ endpoint; chạy probe, chốt quy ước trong `converter.py`; `find_sweet_spot` và Bước 4 (`token_sweep.csv`) |
| 2 | Nguyễn Nghiêm Khánh Tiệp | 2A202603863 | Data & Probe Lead | Gom ảnh BYOD, che PII, gán nhãn `gold.jsonl` (Bước 1); `src/lab25/geometry.py` (kể cả `wilson_ci`); `probe.py`, `converter.py` (Bước 3); viết `enforce_consistency`, `overlay.py` và các hàm bonus trong `src/lab25/bonus.py` |
| 3 | Nguyễn Trần Anh Khôi | 2A202603422 | Core Pipeline Lead | Chạy main + overlay (Bước 5–6, `predictions_main.jsonl`, `overlays/`); kiểm tra kết quả `enforce_consistency`; mục 7 report (ca chữ viết tay) |
| 4 | Nguyễn Đức Minh | 2A202603765 | Stress Test & QA Lead | `DEFENDED_SYSTEM_PROMPT`; abstention & injection (Bước 7, `predictions_stress.jsonl`); các mục còn lại của report; rà soát trước khi nộp |

Nhóm 3 người: xoá dòng 4 ở đây, trong `submission/group_info.json` và trong mục 0 của `submission/report.md`. Chia phần Stress Test & QA cho 3 người và ghi rõ trong cột đóng góp.

Data & Probe Lead viết `src/lab25/geometry.py` (kể cả `wilson_ci`) và Bước 3. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay) của report. Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và các mục còn lại của report.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên sao chép mục mẫu bên dưới, đổi tiêu đề thành họ tên không dấu và MSSV của mình, rồi **tự** điền.

## NguyenNghiemKhanhTiep-2A202603863

- Vai trò: Data & Probe Lead
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## NguyenVoThaiBao-2A202603638

- Vai trò: Infra & Sweep Lead
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## NguyenTranAnhKhoi-2A202603422

- Vai trò: Core Pipeline Lead
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## NguyenDucMinh-2A202603765

- Vai trò: Stress Test & QA Lead
- Phần đã làm (file / commit):
- Điều đã hiểu được:
- Khó khăn và cách xử lý:
