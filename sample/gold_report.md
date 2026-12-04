# So với team-gold và quyết định

Team-gold: `MAU_clip_086_team-gold.xml`

| Annotator | F1 (micro) | Điểm F1 /15 | ID switch | IDsw/100 track-frame |
|---|---|---|---|---|
| MAU_clip_086_sim-hau | 0,99 | 15,0 | 0 | 0,00 |
| MAU_clip_086_sim-luong | 1,00 | 15,0 | 1 | 0,60 |
| MAU_clip_086_sim-minh | 1,00 | 15,0 | 0 | 0,00 |

F1 theo lớp:

| Annotator | Lớp | TP | FP | FN | F1 |
|---|---|---|---|---|---|
| MAU_clip_086_sim-hau | lane | 41 | 0 | 1 | 0,99 |
| MAU_clip_086_sim-hau | road_curb | 88 | 0 | 0 | 1,00 |
| MAU_clip_086_sim-hau | traffic_sign | 35 | 0 | 1 | 0,99 |
| MAU_clip_086_sim-luong | lane | 42 | 0 | 0 | 1,00 |
| MAU_clip_086_sim-luong | road_curb | 88 | 0 | 0 | 1,00 |
| MAU_clip_086_sim-luong | traffic_sign | 36 | 0 | 0 | 1,00 |
| MAU_clip_086_sim-minh | lane | 42 | 0 | 0 | 1,00 |
| MAU_clip_086_sim-minh | road_curb | 88 | 0 | 0 | 1,00 |
| MAU_clip_086_sim-minh | traffic_sign | 36 | 0 | 0 | 1,00 |

Kappa thuộc tính trên cặp khớp với gold (n = số cặp):

| Annotator | Thuộc tính | n | kappa |
|---|---|---|---|
| MAU_clip_086_sim-hau | lane.style | 41 | — |
| MAU_clip_086_sim-hau | lane.color | 41 | — |
| MAU_clip_086_sim-hau | traffic_sign.group | 35 | — |
| MAU_clip_086_sim-luong | lane.style | 42 | — |
| MAU_clip_086_sim-luong | lane.color | 42 | — |
| MAU_clip_086_sim-luong | traffic_sign.group | 36 | — |
| MAU_clip_086_sim-minh | lane.style | 42 | — |
| MAU_clip_086_sim-minh | lane.color | 42 | — |
| MAU_clip_086_sim-minh | traffic_sign.group | 36 | — |

## Phiếu QC 2

Mẫu kiểm: 83 nhãn (≥ 60) · lỗi nặng: 0 · lỗi chính: 2 (2,4%) · lỗi nhẹ: 3 · ca mơ hồ chờ duyệt: 2

**Quyết định: ⏸ Hold** — lý do: còn 2 ca mơ hồ chưa được duyệt.

| Clip | Nhãn đã kiểm | Nhãn trong XML | Trạng thái mẫu |
|---|---:|---:|---|
| clip_086 | 19 | 166 | Đã lấy mẫu |
| clip_024 | 10 | 154 | Đã lấy mẫu |
| clip_126 | 4 | 50 | Đã lấy mẫu |
| clip_158 | 10 | 250 | Đã lấy mẫu |
| clip_164 | 14 | 74 | Đã lấy mẫu |
| clip_224 | 7 | 64 | Đã lấy mẫu |
| clip_357 | 19 | 266 | Đã lấy mẫu |

Chép số liệu vào memo 5 dòng (templates/decision.md). Rủi ro còn lại lấy từ thẻ metadata clip.

## Tệp đầu vào (SHA-256)

- `MAU_clip_024_sim-minh.xml` · `81c53184c5a8237088dd9886856cb13652e8e8d93eda1559fe8ed50cc938973c`
- `MAU_clip_086_sim-hau.xml` · `c878a0b47018788992322af6f7bb08988629b0d9dc5d061273f4211cd91a3ce5`
- `MAU_clip_086_sim-luong.xml` · `6f74525c58ace82972c231c3c4303a5d06be8df096bc324461d3a53225ac1c16`
- `MAU_clip_086_sim-minh.xml` · `2ae13b1f7b8c21bf59136390203aad09ee289f2772e00ef7ccdfb342ee3412dc`
- `MAU_clip_086_team-gold.xml` · `2a67f49746a489adb4da346d74d9399ad322977f4240f4e094f0a1dc22bb068e`
- `MAU_clip_126_sim-minh.xml` · `318b4991e816e9a9e5fa4ee738ea6b9bae85250343df2bf0f3009ecc166f1a60`
- `MAU_clip_158_sim-hau.xml` · `045e0a2f4a66bd59e7b2a997cdde97572a49289485bdbf52e268b20ddb9547a4`
- `MAU_clip_164_sim-hau.xml` · `e9500529cb3d07da823bd4acade43421318cc05a1e16045208c2230289219f99`
- `MAU_clip_224_sim-luong.xml` · `0c5250d4bf86115e592f26277b917e23b46c60b81a977cb72ff7ecad2616ac7f`
- `MAU_clip_357_sim-luong.xml` · `14fd268f4505e17bddca64fb3e2a67f0de6fb980ea52939275f9fd4700e8ee6e`
- `qc2_sheet.csv` · `56c13d33f2b34f0b96ba622c4477f3d777e310ede00ccd170421bbeb1ae16f6d`
