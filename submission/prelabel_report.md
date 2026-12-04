# Báo cáo pre-label

- Model: yolo11n (trọng số COCO, ultralytics), conf ≥ 0,10, nối track bằng IoU ≥ 0,3
- Pre-label: HELLOWORLD_clip_158_model.xml (11 track)
- Đã sửa: HELLOWORLD_clip_158_review.xml (5 track)
- Đã review: 11/11 track pre-label

| Accept | Edit | Delete | Missed |
|---|---|---|---|
| 0 (0%) | 0 (0%) | 11 (100%) | 5 |

Tỉ lệ accept / edit / delete tính trên số track pre-label đã review.
Missed là số track chỉ có trong bản đã sửa. Số này phản ánh các track bỏ sót mà nhóm đã bổ sung.

> Tỉ lệ edit bằng 0: bạn đã mở xem từng track chưa? Giữ nguyên lỗi của model làm đồng thuận cao giả.

## Model bỏ sót (dài nhất trước, chọn tối đa 3 điểm cho báo cáo)

| Track | Lớp | Frame | Số frame |
|---|---|---|---|
| #0 | traffic_light | f0–f49 | 50 |
| #1 | traffic_sign | f0–f49 | 50 |
| #2 | traffic_sign | f0–f49 | 50 |
| #3 | road_curb | f0–f49 | 50 |
| #4 | road_curb | f0–f49 | 50 |

## Chi tiết theo track

| Trạng thái | Track model | Track đã sửa | Lớp | Lý do sửa |
|---|---|---|---|---|
| delete | 0 | — | traffic_light | — |
| delete | 1 | — | traffic_light | — |
| delete | 2 | — | traffic_light | — |
| delete | 3 | — | traffic_light | — |
| delete | 4 | — | traffic_light | — |
| delete | 5 | — | traffic_light | — |
| delete | 6 | — | traffic_light | — |
| delete | 7 | — | traffic_light | — |
| delete | 8 | — | traffic_light | — |
| delete | 9 | — | traffic_light | — |
| delete | 10 | — | traffic_light | — |

## Ghi chú của ai-reviewer (trợ lý AI)

Phần trên do `svmlab.prelabel_acceptance` sinh ra. Phần này là nhận xét sau khi zoom từng track của model.

Đã mở xem cả 11 track. Tỉ lệ edit bằng 0 vì không track nào đủ gần để sửa: script chỉ ghép khi độ giống trung bình trên hợp các frame ≥ 0,5 (đổi lớp cần ≥ 0,90), mà track dài nhất của model chỉ có 13/50 frame.

| Track model | Frame | Thực tế trong ảnh | Xử lý |
|---|---|---|---|
| 0, 6 | f0–f13, f22–f32 | biển cấm rẽ trái, model gọi là traffic_light | xóa, vẽ lại thành traffic_sign prohibitory f0–f49 |
| 1, 3, 4 | f0–f9 | từng bóng hoặc một phần của đèn chính | xóa, vẽ lại một hộp sát vỏ đèn f0–f49, color red rồi green từ f10 |
| 2 | f3–f7 | biển tròn nền xanh, model gọi là traffic_light | xóa, vẽ lại thành traffic_sign information f0–f49 |
| 5, 7 | f16–f20, f29–f34 | bóng xanh của đèn chính | xóa, đã có hộp đèn chính |
| 8 | f34–f38 | hộp đèn bên trái chỉ thấy mặt bên, có một bóng đỏ lộ ra | xóa theo R-SIGN-01, ghi EC-11 |
| 9, 10 | f40–f49 | mảnh của đèn chính và biển khi máy quay lia | xóa |

Ba điều rút ra, kèm số:

1. yolo11n COCO không có lớp lane, road_curb hay biển báo Việt Nam: 11/11 track nó đề xuất đều là traffic_light, trong khi bản đã sửa có 2 road_curb và 2 traffic_sign. Model bỏ sót 5/5 track cuối cùng.
2. Track của model ngắn và đứt: 11 track, dài 4–13 frame, cho một cảnh chỉ có 1 đèn chính dài 50 frame. Nếu giữ nguyên thì vi phạm R-TRK-01 (một phần tử một ID).
3. Pre-label ở clip này không tiết kiệm công (accept 0%, delete 100%). Lợi ích duy nhất: track 8 chỉ ra một hộp đèn bên trái mà vòng gán tay không ai bàn tới, nay thành EC-11.
