# Báo cáo đồng thuận (IAA) · v0 và v1

## IAA v0

- File: MAU_clip_086_sim-hau.xml, MAU_clip_086_sim-luong.xml, MAU_clip_086_sim-minh.xml
- Frame dùng: tất cả 50
- Ghép box/polygon khi IoU ≥ 0,50; polyline khi lệch ≤ 20 px

### sim-hau ↔ sim-luong

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 38 | 2 | 0 | 0,95 | 1,00 | 0,97 | 1,3 | 1,00 |
| road_curb | polyline | 57 | 16 | 15 | 0,78 | 0,79 | 0,79 | 6,4 | 0,00 |
| traffic_sign | rectangle | 35 | 31 | 0 | 0,53 | 1,00 | 0,69 | — | — |

F1 gộp (micro): **0,80**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 38 | 0,00 | cần sửa quy tắc (< 0,6) |
| lane.color | 38 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 35 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **1** trên 130 track-frame đã khớp → **0,77 / 100 track-frame**

### sim-hau ↔ sim-minh

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 38 | 6 | 0 | 0,86 | 1,00 | 0,93 | 1,0 | 1,00 |
| road_curb | polyline | 72 | 16 | 0 | 0,82 | 1,00 | 0,90 | 3,1 | 1,00 |
| traffic_sign | rectangle | 35 | 32 | 0 | 0,52 | 1,00 | 0,69 | — | — |

F1 gộp (micro): **0,84**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 38 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 38 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 35 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 145 track-frame đã khớp → **0,00 / 100 track-frame**

### sim-luong ↔ sim-minh

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 40 | 4 | 0 | 0,91 | 1,00 | 0,95 | 0,5 | 1,00 |
| road_curb | polyline | 73 | 15 | 0 | 0,83 | 1,00 | 0,91 | 3,2 | 1,00 |
| traffic_sign | rectangle | 66 | 1 | 0 | 0,99 | 1,00 | 0,99 | — | — |

F1 gộp (micro): **0,95**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 40 | 0,00 | cần sửa quy tắc (< 0,6) |
| lane.color | 40 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 66 | 0,35 | cần sửa quy tắc (< 0,6) |

ID switch: **1** trên 179 track-frame đã khớp → **0,56 / 100 track-frame**

### Krippendorff α (nominal, gộp mọi annotator)

| Thuộc tính | Số đơn vị | Số annotator | % thô | α | CI 95% (bootstrap, seed 20) | Đọc |
|---|---|---|---|---|---|---|
| traffic_light.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.style | 40 | 3 | 32,8% | -0,500 | [-0,520; -0,488] | không dùng (< 0,667) |
| lane.color | 40 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| traffic_sign.group | 66 | 3 | 77,9% | 0,320 | [0,228; 0,387] | không dùng (< 0,667) |

α có thể thấp dù % thô cao khi một giá trị áp đảo (vd. phần lớn đèn đỏ).
CI bootstrap lấy mẫu lại theo track-frame trong clip này. Các frame liền nhau có thể phụ thuộc nhau.

### Flicker (thuộc tính đổi giữa frame liền kề mà không phải đổi thật)

| Annotator | Flicker | Track-frame | Track có flicker |
|---|---|---|---|
| sim-hau | 0 | 145 | — |
| sim-luong | 0 | 179 | — |
| sim-minh | 0 | 199 | — |

Đổi thật được ước lượng bằng cách bỏ đoạn ngắn hơn `--min-run` frame; nếu có file `--real-changes`, dùng file đó.

### Tệp đầu vào (SHA-256)

- `MAU_clip_086_sim-hau.xml` · `c0d6203bdec46f5388c448a9b60e1a0be46bd3f3d0d85a2bd471e4236df3449e`
- `MAU_clip_086_sim-luong.xml` · `1fb40e3dc50b4c941e07764d35cdd5319da9391742a863612f469646da4c2e8b`
- `MAU_clip_086_sim-minh.xml` · `5f35c880bd041ab52a6db79886a21c0dba63cee64d6261218445153453de7a9d`

## IAA v1

- File: MAU_clip_086_sim-hau.xml, MAU_clip_086_sim-luong.xml, MAU_clip_086_sim-minh.xml
- Frame dùng: tất cả 50
- Ghép box/polygon khi IoU ≥ 0,50; polyline khi lệch ≤ 20 px

### sim-hau ↔ sim-luong

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 41 | 1 | 0 | 0,98 | 1,00 | 0,99 | 1,8 | 0,95 |
| road_curb | polyline | 88 | 0 | 0 | 1,00 | 1,00 | 1,00 | 6,7 | 0,00 |
| traffic_sign | rectangle | 35 | 1 | 0 | 0,97 | 1,00 | 0,99 | — | — |

F1 gộp (micro): **0,99**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 41 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 41 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 35 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **1** trên 164 track-frame đã khớp → **0,61 / 100 track-frame**

### sim-hau ↔ sim-minh

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 41 | 1 | 0 | 0,98 | 1,00 | 0,99 | 1,3 | 0,98 |
| road_curb | polyline | 88 | 0 | 0 | 1,00 | 1,00 | 1,00 | 3,1 | 1,00 |
| traffic_sign | rectangle | 35 | 1 | 0 | 0,97 | 1,00 | 0,99 | — | — |

F1 gộp (micro): **0,99**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 41 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 41 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 35 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 164 track-frame đã khớp → **0,00 / 100 track-frame**

### sim-luong ↔ sim-minh

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| lane | polyline | 42 | 0 | 0 | 1,00 | 1,00 | 1,00 | 1,2 | 0,93 |
| road_curb | polyline | 88 | 0 | 0 | 1,00 | 1,00 | 1,00 | 3,6 | 0,90 |
| traffic_sign | rectangle | 36 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |

F1 gộp (micro): **1,00**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 42 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 42 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 36 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **1** trên 166 track-frame đã khớp → **0,60 / 100 track-frame**

### Krippendorff α (nominal, gộp mọi annotator)

| Thuộc tính | Số đơn vị | Số annotator | % thô | α | CI 95% (bootstrap, seed 20) | Đọc |
|---|---|---|---|---|---|---|
| traffic_light.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.style | 42 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.color | 42 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| traffic_sign.group | 36 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |

α có thể thấp dù % thô cao khi một giá trị áp đảo (vd. phần lớn đèn đỏ).
CI bootstrap lấy mẫu lại theo track-frame trong clip này. Các frame liền nhau có thể phụ thuộc nhau.

### Flicker (thuộc tính đổi giữa frame liền kề mà không phải đổi thật)

| Annotator | Flicker | Track-frame | Track có flicker |
|---|---|---|---|
| sim-hau | 0 | 164 | — |
| sim-luong | 0 | 166 | — |
| sim-minh | 0 | 166 | — |

Đổi thật được ước lượng bằng cách bỏ đoạn ngắn hơn `--min-run` frame; nếu có file `--real-changes`, dùng file đó.

### Tệp đầu vào (SHA-256)

- `MAU_clip_086_sim-hau.xml` · `c878a0b47018788992322af6f7bb08988629b0d9dc5d061273f4211cd91a3ce5`
- `MAU_clip_086_sim-luong.xml` · `6f74525c58ace82972c231c3c4303a5d06be8df096bc324461d3a53225ac1c16`
- `MAU_clip_086_sim-minh.xml` · `2ae13b1f7b8c21bf59136390203aad09ee289f2772e00ef7ccdfb342ee3412dc`

## Phân tích bất đồng


> Lưu ý về bộ mẫu: ba bản là ba lượt gán mô phỏng. Ở v1 chúng dùng chung một nguồn toạ độ rồi mỗi bản lệch vài px, nên F1 0,99–1,00 và độ lệch polyline 1,2–6,7 px không phản ánh mức đồng thuận của ba người thật. Phần đáng học là cách đọc từng bất đồng ở v0.

Ba bất đồng ở v0 đã mở lại ở cùng frame:

1. **clip_086 f0–f39, bảng nền xanh (EC-02, loại B).** sim-minh gán `traffic_sign` group information, sim-luong gán group other, sim-hau không gán. Hệ quả: F1 `traffic_sign` 0,69 ở hai cặp có sim-hau, kappa `traffic_sign.group` 0,35 ở cặp sim-luong ↔ sim-minh, α 0,320 (CI 95% [0,228; 0,387]). Zoom f36 cho thấy đây là bảng tin phường. CR-02 được duyệt, thêm R-SIGN-01. Ở v1 không bản nào gán bảng này, F1 `traffic_sign` 0,99–1,00, còn kappa và α không xác định vì mọi cặp cùng giá trị prohibitory.
2. **clip_086 f6–f11, vạch vàng mờ (EC-01, loại B).** Ba bản mở track `lane` ở f6, f10, f12; recall `lane` 0,86 ở cặp sim-hau ↔ sim-minh. Zoom cho thấy f6 chưa có vệt sơn, f8 thấy vệt dài hơn 40 px. CR-01 được duyệt, sửa R-TRK-04. Ở v1 các bản mở ở f8, f9, f8; F1 `lane` 0,99–1,00, còn lệch 1 frame ở sim-hau.
3. **clip_086 f14–f27, biển cấm bị xe ba gác che (EC-04, loại A).** sim-luong giữ một ID qua khoảng trống 14 frame, hai bản kia tách hai track theo R-TRK-03. ID switch 1 ở hai cặp có sim-luong (0,56 và 0,77 / 100 track-frame). Không đổi quy tắc. sim-luong chưa sửa ở v1 nên ID switch vẫn là 1 (0,60 và 0,61 / 100 track-frame).

Bất đồng về `lane.style` (kappa 0,00, α −0,500 ở v0) là loại A: sim-luong ghi dashed vì vạch mòn ở f42–f49, f24 cho thấy vạch liền (EC-06). Ở v1 cả ba ghi solid nên kappa và α không xác định. `traffic_light.color` không đo được vì clip_086 không có đèn tín hiệu. Flicker bằng 0 ở cả hai vòng vì các bản mô phỏng không đổi thuộc tính giữa các frame.
