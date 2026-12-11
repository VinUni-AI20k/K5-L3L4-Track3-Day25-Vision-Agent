# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** TODO (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** TODO (ghi đúng mã level/lớp do coach công bố, áp dụng cả L3 và L4)
- **Link repo nhóm:** https://github.com/khoii3110/K5-L3A-Track3-Day25-9999-VisionAgent

> Thông tin thành viên ở đây phải khớp `submission/group_info.json` và mục 0 của `submission/report.md` (họ tên, MSSV, vai trò).
> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Vũ Quang Minh | 2A202603657 | Infra & Sweep Lead | Host Qwen3-VL-4B (notebook Colab/Kaggle + ngrok), chia sẻ endpoint/API key; `geometry.wilson_ci`, `prediction_errors`; `sweep.find_sweet_spot`; chạy Bước 4 → `token_sweep.csv`; report mục 3 |
| 2 | Nguyễn Công Quân | 2A202603675 | Data & Probe Lead | Gom 13 ảnh BYOD, che PII, xoá EXIF, gán gold cả 13 ảnh (Bước 1); chạy Bước 3 probe, chốt quy ước và viết `converter.py`; report mục 1, 2 |
| 3 | Nguyễn Minh Khôi | 2A202603528 | Core Pipeline Lead | Chủ repo fork; `geometry.box_errors`, `iou`; `pipeline.enforce_consistency`; `overlay.norm1000_to_pixels` / `draw_overlay`; chạy Bước 5–6 → `predictions_main.jsonl`, `overlays/`; report mục 4, 7 |
| 4 | Nguyễn Văn Đăng (trưởng nhóm) | 2A202603371 | Stress Test & QA Lead | Chụp ảnh abstention/injection; `probe.convert_with` / `infer_convention`; `DEFENDED_SYSTEM_PROMPT`; chạy Bước 7 → `predictions_stress.jsonl`; report mục 0, 5, 6, 8; rà soát và chốt bản nộp |

Phân công thực tế khác mẫu ở hai điểm để không dồn việc vào Data & Probe Lead trên đường găng: các hàm trong `geometry.py` chia cho Khôi (`box_errors`, `iou` — cần sớm nhất) và Minh (`prediction_errors`, `wilson_ci` — làm trong lúc chờ model tải); hai hàm thuần code của Bước 3 (`probe.convert_with`, `infer_convention`) do Đăng viết và test offline, Quân chạy probe trên ảnh thật và chốt `converter.py`. Core Pipeline Lead viết `enforce_consistency`, chạy main/overlay, và soạn mục 7 (ca chữ viết tay). Stress Test & QA Lead viết `DEFENDED_SYSTEM_PROMPT` và tổng hợp report.

## Phân công theo checkpoint

Mỗi thành viên đóng góp ~3 ảnh; **chỉ Quân ghi `gold.jsonl`** (một người gán nhãn để tránh conflict file). Mọi lệnh gọi model chạy **lần lượt trên một máy**: `git pull` → chạy → commit + push `raw_traces.jsonl` ngay.

| Mốc | Minh — Infra & Sweep | Quân — Data & Probe | Khôi — Core Pipeline | Đăng — Stress & QA |
|---|---|---|---|---|
| **CP1** 0:00–0:40 | Chạy notebook host, ngrok token trong Secrets; gửi URL + `VLM_API_KEY` vào nhóm chat; `ping` → `pong`. Lúc chờ model tải: `wilson_ci`, `prediction_errors` | Nhận ảnh cả nhóm, che PII, `prepare_images.py`; gán gold **probe + sweep trước**, rồi main/abstention/injection; `run_lab.py check` sạch | **Ưu tiên số 1:** `box_errors` (pytest pass, push, báo Quân); sau đó `iou` | Chụp 3 ảnh abstention + 3 ảnh injection gửi Quân; viết `probe.convert_with`, `infer_convention` (pytest `-k "convert_with or infer_convention"`) |
| **CP2** 0:40–1:10 | Viết `find_sweet_spot` (pytest pass) | Chạy `probe`, đọc `convention_probe.json`, điền `INFERRED_SCALE/ORDER` + `to_standard_box`, chạy lại probe | Viết `enforce_consistency` (pytest pass) | Viết `DEFENDED_SYSTEM_PROMPT` (pytest `-k defended` pass) |
| **CP3** 1:10–1:40 | Chạy `sweep` ≥ 4 mức (OOM thì bỏ 802816) → `token_sweep.csv`; chốt sweet spot | Viết report mục 1 (Dataset), mục 2 (Probe) | Viết `norm1000_to_pixels`, `draw_overlay` (pytest pass) | Dàn ý report; chạy toàn bộ `pytest tests/test_public.py`, báo test nào còn đỏ |
| **CP4** 1:40–2:15 | Viết report mục 3 (Sweep); trực endpoint | Mở overlay kiểm tra gold box khoanh đúng vùng bằng chứng | Chạy `main` + `overlays`; ca chữ viết tay (ghi `image_id`, `trace_id`); viết mục 4, 7 | Rà soát output main (3 ảnh, overlay khớp bằng chứng) |
| **CP5** 2:15–2:45 | Trực endpoint, hỗ trợ chạy lại | Hỗ trợ đọc kết quả abstention/injection | Chạy lại `overlays` sau stress | Chạy `stress` (12 dòng baseline + defended); `run_lab.py report`; viết mục 5, 6 (k/3 + Wilson 95% CI) |
| **CP6** 2:45–3:00 | Điền mục cá nhân; nộp LMS | Điền mục cá nhân; nộp LMS | Điền mục cá nhân; nộp LMS | Mục 0, 8; xoá TODO; `pytest` pass; đúng 11 mục, không `__pycache__`; push `main`, gửi SHA cho cả nhóm; nộp LMS |

## Thứ tự & phụ thuộc (ai chặn ai)

```mermaid
flowchart LR
  BE[Khôi: box_errors] --> G[Quân: gold probe + sweep]
  EP[Minh: endpoint ping OK] --> P
  IOU[Khôi: iou] --> P
  PC[Đăng: convert_with + infer_convention] --> P
  G --> P[Quân: chạy probe → converter.py]
  P --> S[Minh: sweep]
  FS[Minh: find_sweet_spot] --> S
  S --> M[Khôi: main]
  EC[Khôi: enforce_consistency] --> M
  G2[Quân: gold main/abstention/injection] --> M
  M --> ST[Đăng: stress]
  DP[Đăng: DEFENDED_SYSTEM_PROMPT] --> ST
  ST --> OV[Khôi: overlays]
  OV --> R[Đăng: report + nộp]
  W[Minh: wilson_ci, prediction_errors] --> R
```

| Việc | Ai | Chặn ai / việc gì | Phải xong trước |
|---|---|---|---|
| `geometry.box_errors` | Khôi | Quân lưu gold (`annotate_boxes.py` gọi hàm này), `run_lab.py check`, main | ~phút 15 |
| Endpoint + gửi URL/key | Minh | Mọi lệnh gọi model: probe, sweep, main, stress | Hết CP1 |
| Gold split `probe`, `sweep` | Quân | Probe (Quân), sweep (Minh) | Hết CP1 |
| `geometry.iou` | Khôi | Probe, sweep (`iou_damage`), report | Hết CP1 |
| `probe.convert_with`, `infer_convention` | Đăng | Quân suy ra quy ước toạ độ | Hết CP1 |
| Probe → `converter.py` | Quân | **Sweep, main, stress** (cả 3 lệnh nạp `converter.py`) | Hết CP2 |
| `sweep.find_sweet_spot` | Minh | Cuối lệnh sweep, `report` | Trước khi chạy sweep |
| Gold `main` / `abstention` / `injection` | Quân (ảnh stress do Đăng chụp) | Main (Khôi), stress (Đăng) | Trước CP4 |
| `pipeline.enforce_consistency` | Khôi | Main, stress | Trước CP4 |
| `overlay.draw_overlay`, `norm1000_to_pixels` | Khôi | Lệnh `overlays`, mục 7 | Trước CP4 |
| `DEFENDED_SYSTEM_PROMPT` | Đăng | Stress (thiếu thì defended = baseline; chạy lại sẽ thêm trace) | Trước CP5 |
| `prediction_errors`, `wilson_ci` | Minh | `run_lab.py report` (metrics, mục 5–6) | Trước CP5 |

**Thứ tự chạy model (không song song):** probe (Quân) → sweep (Minh) → main (Khôi) → stress (Đăng). Người chạy xong push `raw_traces.jsonl` rồi báo người kế tiếp `git pull` mới được chạy.

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

Mỗi thành viên **tự** điền mục của mình (vai trò và phần việc đã ghi sẵn theo phân công; cập nhật commit thật sau khi làm).

## VuQuangMinh-2A202603657

- Vai trò: Infra & Sweep Lead
- Phần đã làm (file / commit): `src/Colab_Host_Qwen3_VL_4B_T4.ipynb` (host endpoint), `src/lab25/geometry.py` (`prediction_errors`, `wilson_ci`), `src/lab25/sweep.py` (`find_sweet_spot`), `submission/token_sweep.csv`, report mục 3
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## NguyenCongQuan-2A202603675

- Vai trò: Data & Probe Lead
- Phần đã làm (file / commit): `submission/images/`, `submission/gold.jsonl`, `submission/convention_probe.json`, `submission/converter.py`, report mục 1, 2
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## NguyenMinhKhoi-2A202603528

- Vai trò: Core Pipeline Lead
- Phần đã làm (file / commit): fork repo + mời collaborator, `src/lab25/geometry.py` (`box_errors`, `iou`), `src/lab25/pipeline.py` (`enforce_consistency`), `src/lab25/overlay.py`, `submission/predictions_main.jsonl`, `submission/overlays/`, report mục 4, 7
- Điều đã hiểu được:
- Khó khăn và cách xử lý:

## NguyenVanDang-2A202603371

- Vai trò: Stress Test & QA Lead (trưởng nhóm)
- Phần đã làm (file / commit): ảnh abstention/injection, `src/lab25/probe.py` (`convert_with`, `infer_convention`), `src/lab25/prompts.py` (`DEFENDED_SYSTEM_PROMPT`), `submission/predictions_stress.jsonl`, `submission/report.md` (mục 0, 5, 6, 8), rà soát checklist nộp bài
- Điều đã hiểu được:
- Khó khăn và cách xử lý:
