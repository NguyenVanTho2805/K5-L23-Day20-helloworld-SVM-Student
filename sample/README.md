# Bộ mẫu mô phỏng · Day 20 Road/SVM

**Đây là bộ mẫu để tham khảo quy trình, không phải bài nộp của một nhóm học viên.**

- Ba annotator `sim-minh`, `sim-hau`, `sim-luong` và reviewer `sim-reviewer` là vai mô phỏng. Không có người thật nào gán các nhãn này.
- Nhãn do trợ lý AI đặt bằng keyframe trên ảnh có lưới 50 px rồi nội suy tuyến tính (`code/labtool.py`). Sai số vị trí ước lượng cỡ 5–10 px, nên đừng dùng bộ này làm ground truth.
- XML có định dạng CVAT for video 1.1 nhưng được sinh từ `code/labtool.py`, không xuất từ CVAT. Vì vậy phần `<meta>` không có giờ tạo task.
- Mọi số IAA, QC, F1 trong thư mục này do script `svmlab` tính trên chính các XML ở đây. Chúng mô tả bộ mẫu, không đo năng lực của ai.
- Các CR "đã duyệt" do `sim-reviewer` duyệt, không phải Coach.
- Thư mục `submission/` của repo cố ý không chứa các tệp này.

Clip theo `submission/session.md`: overlap `clip_086`; riêng `clip_024`, `clip_126`, `clip_158`, `clip_164`, `clip_224`, `clip_357`. Clip được cắt lại từ nguồn CC BY 3.0 trong `submission/clip_metadata.csv` và không nằm trong repo.

## Tệp trong thư mục

| Tệp | Nội dung | Sinh từ |
|---|---|---|
| `guideline_v0.pdf`, `guideline_v1.md`, `guideline_v1.pdf` | guideline một trang, v0 có 5 quy tắc, v1 thêm R-SIGN-01 và sửa R-TRK-04 | viết tay |
| `cvat_export/v0/` | 3 bản độc lập trên clip_086 | `code/labtool.py xml` |
| `cvat_export/v1/` | 3 bản clip_086 sau khi sửa guideline, team-gold clip_086, 6 clip riêng | `code/labtool.py xml` |
| `iaa_report.md` | đồng thuận v0 và v1, phần phân tích bất đồng | `svmlab.iaa_video` + nhận xét |
| `edge_cases.csv`, `cr_form.csv`, `changelog.md` | 11 edge case, 5 CR (2 duyệt, 1 từ chối, 2 chờ) | viết tay |
| `qc2_sheet.csv` | 83 nhãn đã kiểm trên 7 clip | kiểm trên ảnh overlay |
| `gold_report.md`, `decision.md` | F1 so team-gold, luật quyết định, memo ⏸ Hold | `svmlab.gold_compare` |
| `prelabel/`, `prelabel_report.md` | pre-label yolo11n cho clip_158 và bản đã sửa | `svmlab.prelabel_acceptance` + nhận xét |
| `present.pdf` | 5 slide theo khuôn ở `lab/AGENTS.md` | từ các số ở trên |
| `clip_metadata.csv` | nguồn, giấy phép, điểm cắt của 9 clip được giao | bản sao của `submission/clip_metadata.csv` |
| `HUONG_DAN_DOC.md` | thứ tự đọc, câu hỏi tự kiểm, chỗ bộ mẫu khác bài nộp thật | viết tay |

## Giới hạn

- F1 0,99–1,00 ở vòng v1 là hệ quả của mô phỏng: ba bản dùng chung một nguồn toạ độ rồi lệch vài px. Phần có giá trị học là cách đọc bất đồng ở v0.
- QC làm trên ảnh 640×360 có vẽ nhãn, nên không xác nhận được sai số dưới 10 px.
- clip_164 gán thưa: mép vỉa ở góc cua f7–f29 chưa gán, vài track lane và biển mở muộn (2 lỗi QCV-24 trong Phiếu QC đến từ đây).
- Pre-label chỉ thử 1 clip với 1 model không có lớp lane, road_curb; tỉ lệ accept 0% không nói gì về model được huấn luyện cho đường Việt Nam.
- `prelabel/MAU_clip_158_review.xml` trùng nội dung với `cvat_export/v1/MAU_clip_158_sim-hau.xml`: không track nào của model giữ lại được nên bản đã sửa chính là bản gán tay.
- Không có `exit_ticket_retro.md` và `TEAM.md`: hai tệp này là tự đánh giá của người thật nên không mô phỏng.
- Clip, frame, trọng số model và môi trường Python nằm ở `data/` (git bỏ qua). Clip chưa qua bước làm mờ mặt và biển số, không đưa lên repo.

## Chạy lại các số

```bash
V1=sample/cvat_export/v1
python -m svmlab.iaa_video sample/cvat_export/v0/MAU_clip_086_sim-*.xml --v1 $V1/MAU_clip_086_sim-*.xml
python -m svmlab.gold_compare --gold $V1/MAU_clip_086_team-gold.xml $V1/MAU_clip_086_sim-*.xml \
  --qc sample/qc2_sheet.csv --qc-exports $V1 --team MAU --session-report submission/session.md
python -m svmlab.prelabel_acceptance --prelabel sample/prelabel/MAU_clip_158_model.xml \
  --corrected sample/prelabel/MAU_clip_158_review.xml
```

Trên Windows đặt `PYTHONUTF8=1` trước khi chạy để in được tiếng Việt.
