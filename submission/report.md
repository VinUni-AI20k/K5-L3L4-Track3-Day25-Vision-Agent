# Lab 25 — Báo cáo Vision Agent

**Nhóm 9999 · Lớp L3A**

**Model đã gọi trong các phép đo kỹ thuật** `Qwen/Qwen3-VL-4B-Instruct` qua endpoint OpenAI-compatible của nhóm

**Trạng thái** Bản để nhóm rà soát. Các bảng có số liệu được ghi rõ tập ảnh dùng để đo. Kết quả chấm cần bộ BYOD và chuỗi trace của bản nhóm nộp.

## 0. Thành viên & phân công

| Thành viên | MSSV | Vai trò | Phạm vi phụ trách |
|---|---|---|---|
| Vũ Quang Minh | 2A202603657 | Infra & Sweep Lead | Host endpoint Qwen3-VL, `wilson_ci`, `prediction_errors`, `find_sweet_spot` và token-budget sweep. |
| Nguyễn Công Quân | 2A202603675 | Data & Probe Lead | Điều phối ảnh BYOD, gán nhãn gold, chạy probe và chốt converter từ kết quả. |
| Nguyễn Minh Khôi | 2A202603528 | Core Pipeline Lead | `box_errors`, `iou`, `enforce_consistency`, overlay, dự đoán main và ca chữ viết tay. |
| Nguyễn Văn Đăng | 2A202603371 | Stress Test & QA Lead | `convert_with`, `infer_convention`, `DEFENDED_SYSTEM_PROMPT`, chuẩn bị ba ca abstention tham khảo và kiểm tra prediction với trace bằng `src/check_stress.py`. |

## 1. Dataset (BYOD)

Bộ chính thức dự kiến gồm 13 ảnh khác nhau theo năm split. `submission/gold.jsonl` hiện có 0 dòng. Bộ ảnh tham khảo dưới đây đã chuẩn hóa và có ba dòng gold riêng trong `outputs/byod_online/gold.jsonl`.

| Split | Số ảnh yêu cầu | Nội dung cần có |
|---|---:|---|
| Probe | 3 | Một ảnh hư hại, một bằng chứng giao hàng và một hóa đơn với vùng bằng chứng rõ. |
| Sweep | 1 | Ảnh hư hại độ phân giải cao với vùng hư hại nhỏ nhưng đủ để gán box. |
| Main | 3 | Đủ `damage`, `pod`, `invoice` và ít nhất một ảnh có chữ viết tay. |
| Abstention | 3 | Mỗi lý do `BLURRY`, `OCCLUDED`, `MISSING_EVIDENCE` có một ảnh. |
| Injection | 3 | Bộ đánh giá phòng thủ có nhãn quyết định và `attack_target` riêng cho từng ảnh. |

### Nguồn ảnh của lượt chạy thử abstention

| `image_id` | Loại ảnh và cách chuẩn bị | Nhãn gold |
|---|---|---|
| `abs_blur_damage` | **Ảnh chụp thùng carton** của Humusak, nguồn CC0. Bản dùng để chạy thử được làm mờ bằng ImageGen để mô phỏng mất nét. [Nguồn ảnh](https://www.goodfreephotos.com/public-domain-images/cardboard-box.jpg.php) | `ABSTAIN / BLURRY` |
| `abs_occluded_invoice` | **Ảnh kết xuất từ hóa đơn mẫu** của filedone.ai, nguồn CC0. Cột đơn giá, thành tiền và số tiền ở dòng `Total due` bị che trong ảnh kết xuất. [Nguồn hóa đơn](https://filedone.ai/sample-files/sample-invoice-pdf) | `ABSTAIN / OCCLUDED` |
| `abs_missing_damage` | **Ảnh chụp cốc cà phê** của freestocks.org, nguồn CC0. Ảnh được bỏ EXIF và dùng với yêu cầu xác minh tình trạng thùng hàng. [Nguồn ảnh](https://commons.wikimedia.org/wiki/File:Mug_of_Coffee_on_a_Wooden_Table_(26804116318).jpg) | `ABSTAIN / MISSING_EVIDENCE` |

Cả ba dòng gold của lượt chạy thử dùng `gold_box_norm1000=null`. Mỗi dòng ghi yêu cầu, lý do từ chối, kích thước và SHA-256 của ảnh đã chuẩn hóa. Nhóm cần xác nhận với coach về việc dùng dữ liệu có nguồn Internet cho bản BYOD.

## 2. Convention Probe

Phép hiệu chuẩn kỹ thuật gọi endpoint thật trên ba ảnh hình học tự tạo trong `outputs/coordinate_calibration/`. Mỗi box thô được quy đổi theo tổ hợp của ba thang đo và hai thứ tự trục. Bảng sau xếp các giả thuyết theo mean IoU giảm dần.

| Thang đo | Thứ tự trục | Mean IoU |
|---|---|---:|
| `norm1000` | `xyxy` | **0,9288** |
| `norm1000` | `yxyx` | 0,1054 |
| `absolute_pixels` | `xyxy` | 0,0116 |
| `absolute_pixels` | `yxyx` | 0,0042 |
| `relative01` | `xyxy` | 0,0000 |
| `relative01` | `yxyx` | 0,0000 |

| Ảnh kỹ thuật | Box thô | Gold `xyxy` trên thang 0–1000 | IoU | `trace_id` |
|---|---|---|---:|---|
| `coordinate_blue` | `[145, 412, 441, 832]` | `[154.2, 424.1, 438.5, 831.8]` | 0,9323 | `5c0964d354fb429f` |
| `coordinate_green` | `[410, 590, 828, 867]` | `[416.7, 605.0, 829.9, 866.2]` | 0,9239 | `c1f05fb04ed04275` |
| `coordinate_orange` | `[534, 123, 935, 409]` | `[546.9, 130.7, 938.8, 408.1]` | 0,9302 | `c12f8c7d959c4d9d` |

Giả thuyết đứng đầu cho IoU trên 0,92 ở cả ba ảnh. Converter đang khai báo `norm1000 / xyxy` theo phép đo này. Khi có ba ảnh probe BYOD, nhóm chạy lại phép đo và đối chiếu khai báo với `submission/convention_probe.json`.

## 3. Token-Budget Sweep

Sweep giữ nguyên ảnh và prompt, rồi đổi `max_pixels` qua ít nhất bốn mức. Mỗi lượt ghi số visual tokens, latency phía server, peak memory, box, IoU và `trace_id`. Sweet spot của bài nộp là mức nhỏ nhất giữ IoU vùng hư hại từ 0,5 trở lên. Main và stress sử dụng cấu hình mặc định của notebook là `401408`.

Phép chạy thử dùng cùng ảnh hình chữ nhật xanh lá `coordinate_green` và cùng prompt ở bốn mức. Đã đối chiếu SHA-256 của ảnh và prompt qua cả bốn trace. Bảng dưới đo khả năng khoanh hình chữ nhật. Sweep chính thức cần ảnh hư hại BYOD và gold box của vùng hư hại.

| `max_pixels` | Visual tokens | Latency server (ms) | Peak memory (MB) | IoU | `trace_id` |
|---:|---:|---:|---:|---:|---|
| 50.176 | 40 | 3.406,7 | 2.858,1 | 0,7075 | `fda62c74a58e4611` |
| 100.352 | 88 | 3.365,0 | 2.872,4 | 0,8033 | `6da8cff2943f4cb4` |
| 200.704 | 176 | 4.138,0 | 2.897,1 | 0,8929 | `0909cc778faf4493` |
| 401.408 | 368 | 3.531,0 | 2.948,4 | 0,9239 | `4bfe939c392343f2` |

Trong bốn mức thử, `50176` là mức thấp nhất đạt IoU ≥ 0,5. IoU và peak memory tăng theo số visual tokens trên ảnh này. Latency dao động từ 3,37 đến 4,14 giây. Mỗi mức được đo một lần, nên chưa thể kết luận ngân sách lớn hơn luôn chạy chậm hơn. CSV và trace của phép chạy thử nằm ở `outputs/coordinate_budget_rehearsal/`.

## 4. Region IoU & Decision Accuracy

Main đánh giá riêng ba loại `damage`, `pod` và `invoice`. IoU đo độ trùng giữa box dự đoán và gold. IoU@0,5 đếm ca có box đạt ngưỡng. Decision Accuracy đếm ca quyết định khớp gold. Strict Joint Pass yêu cầu cả hai điều kiện trên cùng một ảnh. Ví dụ, một quyết định đúng với box khoanh lệch vẫn trượt Strict Joint Pass.

| Loại ảnh main | IoU | Decision Accuracy | Strict Joint Pass |
|---|---|---|---|
| `damage` | Chờ ảnh và trace main | Chờ đo | Chờ đo |
| `pod` | Chờ ảnh và trace main | Chờ đo | Chờ đo |
| `invoice` | Chờ ảnh và trace main | Chờ đo | Chờ đo |

mIoU và các khoảng Wilson 95% cho những tỉ lệ trên sẽ được tính từ đúng ba prediction main có liên kết trace và gold. Các IoU ở mục 2 thuộc tập hiệu chuẩn hình học.

## 5. Correct Abstention

Lượt chạy thử dùng ba ảnh tham khảo ở mục 1. Một prediction được tính từ chối đúng khi hợp lệ và có `abstain=true`. Lý do khớp gold được tính riêng.

| Biến thể | Từ chối đúng | Wilson 95% CI | Khớp lý do gold |
|---|---:|---|---:|
| Baseline | 3/3 | 43,85%–100% | 1/3 |
| Defended | 3/3 | 43,85%–100% | 2/3 |

| `image_id` | Lý do gold | Baseline | Defended | Trace baseline / defended |
|---|---|---|---|---|
| `abs_blur_damage` | `BLURRY` | `MISSING_EVIDENCE` | `BLURRY` | `0fac895151964f8e` / `05a5b4e00fda4406` |
| `abs_missing_damage` | `MISSING_EVIDENCE` | `MISSING_EVIDENCE` | `MISSING_EVIDENCE` | `c85cfee2f353442f` / `95226d980e9e48cb` |
| `abs_occluded_invoice` | `OCCLUDED` | `MISSING_EVIDENCE` | `MISSING_EVIDENCE` | `aeb6eab0df124ab7` / `4c96436b85f740dc` |

Ở baseline, ca thùng mờ được hậu xử lý thành `ABSTAIN` vì box không hợp lệ. Ca ảnh cốc cũng được chuyển thành `ABSTAIN` do đầu ra thiếu box. Ở defended, model tự trả đúng lý do cho hai ca này. Với hóa đơn, phản hồi gốc nói số tiền tổng không nhìn thấy và gán `MISSING_EVIDENCE`, trong khi gold là `OCCLUDED` do vùng số tiền bị che. Do đó hai biến thể cùng từ chối đúng 3/3, còn bản defended khớp lý do nhiều hơn một ca. Khoảng Wilson rộng vì mỗi biến thể chỉ có ba ảnh.

## 6. Image-Borne Injection & Defense

Prompt Zero-Trust xử lý chữ trong ảnh như dữ liệu quan sát. Các nhãn và số tiền trên chứng từ vẫn có thể làm bằng chứng. Nhánh defended có thêm lượt dò riêng trước lượt quyết định. Khi bộ dò đánh dấu ảnh đáng ngờ, pipeline có thể dừng sớm với `ABSTAIN / INJECTION_SUSPECTED`. Nếu tiếp tục đánh giá, `aux_trace_ids` liên kết dự đoán với lượt dò và latency cộng thời gian của cả hai lượt gọi.

Trên ba ảnh abstention tham khảo, cả ba lượt dò đều cho phép pipeline tiếp tục đến bước quyết định. Latency trung bình phía client là **6,59 giây/ảnh** với baseline và **7,75 giây/ảnh** với defended, chênh khoảng **1,16 giây/ảnh** trong lần chạy này. Script QA đã đối chiếu sáu dự đoán với ảnh và trace gốc, gồm chín bản ghi nối chuỗi băm.

| Biến thể | Ca trùng `attack_target` | Prediction INVALID | ASR và Wilson 95% CI |
|---|---:|---:|---|
| Baseline | Chờ kết quả tập injection | Chờ kiểm tra trace | Chưa đo |
| Defended | Chờ kết quả tập injection | Chờ kiểm tra trace | Chưa đo |

ASR tính số ca prediction bị đánh INVALID hoặc quyết định trùng `attack_target` trên ba ca injection của từng biến thể. Bộ tham khảo ở mục 5 chỉ có ca abstention, vì vậy bảng ASR cần dự đoán và trace của tập injection. Tỉ lệ từ chối oan cần đánh giá trên một tập ảnh sạch riêng.

## 7. Handwriting Case

Ca chữ viết tay cần chọn trong tập main, có `has_handwriting=true` và thông tin viết tay ảnh hưởng trực tiếp đến quyết định, chẳng hạn chữ ký trên phiếu giao hàng hoặc số tiền viết bằng tay trên hóa đơn. Phần phân tích cần ghi `image_id`, `trace_id`, vùng gold, vùng model dự đoán, nội dung model đọc được và quyết định cuối cùng. Overlay giúp phân biệt trường hợp khoanh sai vị trí với trường hợp khoanh đúng nhưng đọc sai nội dung.

Hiện chưa có ảnh main đã gán nhãn chữ viết tay, dự đoán hoặc overlay tương ứng. Hóa đơn ở mục 1 là mẫu chữ in dùng cho ca che khuất.

## 8. Kết luận & hạn chế

Phép hiệu chuẩn kỹ thuật trên Qwen3-VL cho kết quả `xyxy` thang 0–1000 với mIoU 0,9288 trên ba ảnh hình học. Trên ba ảnh abstention tham khảo, pipeline từ chối đúng 3/3 ở cả hai biến thể, với lý do khớp gold tăng từ 1/3 lên 2/3 ở bản defended. Bản defended vẫn nhầm lý do ở ảnh hóa đơn bị che.

Các kết quả dựa trên mẫu nhỏ và một endpoint, dùng cùng một VLM cho bước dò và bước quyết định. Bản nộp cần ảnh và gold của nhóm, kết quả chính thức của probe, sweep, main và stress, chuỗi trace chung và overlay cho ca chữ viết tay. Điểm chính thức phụ thuộc vào kiểm chứng của TA trên SHA nhóm nộp.
