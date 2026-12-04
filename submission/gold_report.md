# So với team-gold và quyết định

Team-gold: `HELLOWORLD_clip_086_team-gold.xml`

| Annotator | F1 (micro) | Điểm F1 /15 | ID switch | IDsw/100 track-frame |
|---|---|---|---|---|
| HELLOWORLD_clip_086_ai-1 | 0,99 | 15,0 | 0 | 0,00 |
| HELLOWORLD_clip_086_ai-2 | 1,00 | 15,0 | 1 | 0,60 |
| HELLOWORLD_clip_086_ai-3 | 1,00 | 15,0 | 0 | 0,00 |

F1 theo lớp:

| Annotator | Lớp | TP | FP | FN | F1 |
|---|---|---|---|---|---|
| HELLOWORLD_clip_086_ai-1 | lane | 41 | 0 | 1 | 0,99 |
| HELLOWORLD_clip_086_ai-1 | road_curb | 88 | 0 | 0 | 1,00 |
| HELLOWORLD_clip_086_ai-1 | traffic_sign | 35 | 0 | 1 | 0,99 |
| HELLOWORLD_clip_086_ai-2 | lane | 42 | 0 | 0 | 1,00 |
| HELLOWORLD_clip_086_ai-2 | road_curb | 88 | 0 | 0 | 1,00 |
| HELLOWORLD_clip_086_ai-2 | traffic_sign | 36 | 0 | 0 | 1,00 |
| HELLOWORLD_clip_086_ai-3 | lane | 42 | 0 | 0 | 1,00 |
| HELLOWORLD_clip_086_ai-3 | road_curb | 88 | 0 | 0 | 1,00 |
| HELLOWORLD_clip_086_ai-3 | traffic_sign | 36 | 0 | 0 | 1,00 |

Kappa thuộc tính trên cặp khớp với gold (n = số cặp):

| Annotator | Thuộc tính | n | kappa |
|---|---|---|---|
| HELLOWORLD_clip_086_ai-1 | lane.style | 41 | — |
| HELLOWORLD_clip_086_ai-1 | lane.color | 41 | — |
| HELLOWORLD_clip_086_ai-1 | traffic_sign.group | 35 | — |
| HELLOWORLD_clip_086_ai-2 | lane.style | 42 | — |
| HELLOWORLD_clip_086_ai-2 | lane.color | 42 | — |
| HELLOWORLD_clip_086_ai-2 | traffic_sign.group | 36 | — |
| HELLOWORLD_clip_086_ai-3 | lane.style | 42 | — |
| HELLOWORLD_clip_086_ai-3 | lane.color | 42 | — |
| HELLOWORLD_clip_086_ai-3 | traffic_sign.group | 36 | — |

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

- `HELLOWORLD_clip_024_ai-3.xml` · `4c8aec629dc41de3e3fc55e452ab07270c1743aae71f59f20e53afb443bc0deb`
- `HELLOWORLD_clip_086_ai-1.xml` · `9b4088f1007166d78e179ac3f849af0bce93ba8187a434d935f3ce37031c5cdc`
- `HELLOWORLD_clip_086_ai-2.xml` · `92dfc41e3bdd24ea7174755dff0344d10b40e32a8568e76284a0e29a774d8f7b`
- `HELLOWORLD_clip_086_ai-3.xml` · `9f33bd5df5df3d781d785eac51f36d9bca280017580c8adf862574cfaf3226db`
- `HELLOWORLD_clip_086_team-gold.xml` · `d7e202c86e3b51c9548c08bdb87b0e896542cb42ce07aa3824146d1cccec2b88`
- `HELLOWORLD_clip_126_ai-3.xml` · `cbee5fc7d304b404f93bff15d76bb13c5803417ca8f50aab108ffcac98f6c91e`
- `HELLOWORLD_clip_158_ai-1.xml` · `da90b0ea85747a3d2aa27aee961ca7856d0b590f55a41fa5513ca39864fe5fd5`
- `HELLOWORLD_clip_164_ai-1.xml` · `bb94860241daf18a3eff839ee06c8b45ba3076a5222d1224bc7041147ebd00e1`
- `HELLOWORLD_clip_224_ai-2.xml` · `a00e476dbdb9cf792b74b4797f80aacc705657dc798cff215f857c4f1d6d4e40`
- `HELLOWORLD_clip_357_ai-2.xml` · `690f570c1750c5c32c51d302f65304bfaa884132e2658424a2a00679459c6136`
- `qc2_sheet.csv` · `56c13d33f2b34f0b96ba622c4477f3d777e310ede00ccd170421bbeb1ae16f6d`
