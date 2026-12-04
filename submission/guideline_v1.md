# Guideline v1 · Nhóm HELLOWORLD (nhãn do trợ lý AI gán) · Road v2.0 · Ngày 04/12/2026

Phạm vi: 7 clip phải nộp (overlap clip_086 và 6 clip riêng clip_024, 126, 158, 164, 224, 357), mỗi clip 10 s, 5 fps, 50 frame. Chỉ gán phần tử đường, không gán xe, người. Cách vẽ từng lớp theo Road v1.0 §3 (Ngày 11), tên nhãn và thuộc tính theo Road v2.0 trong `cvat/labels.json`.

## 1. Lớp cốt lõi (4 lớp) và lý do

| Lớp | Kiểu | Thuộc tính bắt buộc | Vì sao chọn (theo clip của nhóm) |
|---|---|---|---|
| lane | polyline | position, style, color, kind | Vạch đứt trắng giữa đường rõ ở clip_024, clip_357; vạch mờ ban đêm ở overlap clip_086. style, color dùng để đo kappa |
| road_curb | polyline | — | Có ở cả 7 clip, là ranh giới duy nhất ở clip không có vạch như clip_126 |
| traffic_light | rectangle | color (đổi theo frame), type | clip_158 có đèn đổi màu thật trong clip (để kiểm flicker), clip_164 có cụm đèn giao lộ |
| traffic_sign | rectangle | group | Biển cấm ở clip_086, clip_357; biển phụ dưới biển cấm ở clip_357; biển chữ nền xanh ở clip_164. group dùng để đo kappa |

Không chọn drivable: trên đường hỗn hợp xe máy, mép vùng lái trùng road_curb, mà vẽ polygon đủ 50 frame tốn công lại không thêm chỉ số đo nào mới. Không chọn crosswalk, stop_line, road_arrow, road_text vì mỗi lớp chỉ có ở 1–2 clip. Vùng không gán: nắp capo và taplô xe quay (clip_126, clip_357), vệt đèn phản chiếu trên mặt đường ướt.

Cách vẽ: lane đặt trên tâm vệt sơn, từ gần xe ra xa, vạch đứt là một polyline, lệch tâm ≤ 5 px. road_curb đặt ở chân vỉa, chỗ mặt đường gặp bó vỉa. traffic_light và traffic_sign là hộp sát vỏ đèn hoặc mép tấm biển, không gồm cột; biển phụ có hộp riêng, group = supplementary.

## 2. Quy tắc cho video

1. [R-TRK-01] ID ổn định. Khi một vạch, mép, đèn hoặc biển còn trong khung hình, thì track phải giữ đúng một ID từ frame đầu đến frame cuối nó xuất hiện, đạt 0 ID switch khi tự kiểm bằng `check_tracks`. Dương: vạch R1 ở clip_024 giữ một ID cả 50 frame. Âm: mỗi vệt của vạch đứt mở một track. Nguồn: Road v1.0 §3 (vạch đứt là một polyline). v0.
2. [R-TRK-02] Khi bị che. Khi phần tử bị xe hoặc người che một phần, thì vẫn vẽ phần thấy được, nối qua đoạn bị che và bật occluded; khi bị che kín, giữ track và nội suy qua nếu kéo dài ≤ 5 frame liên tiếp (1 s), đạt không có đoạn occluded nào dài hơn 5 frame. Dương: vạch ở clip_086 bị xe máy che 2–3 frame. Nguồn: Road v1.0 §3. v0.
3. [R-TRK-03] Kết thúc track. Khi phần tử ra khỏi khung hình, bị che kín quá 5 frame, hoặc nhỏ dưới ngưỡng (đèn, biển cao < 8 px; vạch, mép thấy được dài < 40 px), thì đặt outside ở frame đầu tiên không còn đạt, đạt lệch ≤ 1 frame so với lúc phần tử biến mất. Nguồn: Road v1.0 §3 (ngưỡng 8 px). v0.
4. [R-TRK-04] Mở track mới. Khi một phần tử mới vào khung hình và đạt ngưỡng ở R-TRK-03, hoặc hiện lại sau khi bị che kín quá 5 frame, thì mở track mới tại frame đầu tiên đạt ngưỡng, đạt mỗi track bắt đầu đúng frame ± 1. Vạch mờ chỉ được mở track ở frame đầu tiên thấy chính vệt sơn dài ≥ 40 px khi zoom 200%, không suy ra từ frame sau. v1 (CR-01).
5. [R-LIGHT-01] Thuộc tính đổi theo thời gian. Khi đèn đổi màu thật, thì color của traffic_light đổi tại frame đầu tiên thấy màu mới sáng rõ, frame nhòe hoặc chói giữ màu trước đó; mọi thuộc tính khác (position, style, color, kind của lane; group của biển; type của đèn) cố định suốt track, đạt flicker = 0. Dương: đèn ở clip_158 đổi từ đỏ sang xanh một lần. v0.
6. [R-SIGN-01] Chỉ biển báo giao thông. Khi gặp bảng tin, biển tên đường, bảng quảng cáo, mặt sau của biển hoặc hộp đèn không thấy mặt đèn, thì không gán traffic_sign hay traffic_light, đạt 0 track loại này trong bản xuất. Dương: biển cấm tròn ở clip_086. Âm: bảng tin phường nền xanh ở clip_086 f0–f39. v1 (CR-02).

## 3. Ca còn để ngỏ sau v1

- Xe quay đổi làn làm position của vạch đổi từ L1 sang R1 (clip_357 f28–f44): CR-04 chờ duyệt, tạm giữ position theo frame đầu.
- Vạch sơn liền sát chân dải phân cách (clip_357): bản mẫu đang gán cả lane solid và road_curb, chưa có CR.
