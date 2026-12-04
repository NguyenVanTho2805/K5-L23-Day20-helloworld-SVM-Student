# Ghi chú về phần do AI làm

Gói nộp này do một trợ lý AI (Claude Code) dựng theo yêu cầu của reviewer. Reviewer là người, không tự gán nhãn. Tệp này nói rõ phần nào do AI làm để người chấm không hiểu nhầm.

## Ai làm gì

| Bí danh trong tệp | Là ai | Phần việc |
|---|---|---|
| `ai-1`, `ai-2`, `ai-3` | cùng một trợ lý AI, ba lượt gán | XML trong `cvat_export/v0/`, `cvat_export/v1/` |
| `team-gold` | trợ lý AI | bản phân xử clip_086 |
| `ai-reviewer` | trợ lý AI | Phiếu QC 2, duyệt hoặc từ chối CR, ghi chú pre-label |
| reviewer (người) | chủ repo | giao việc; chưa xác nhận từng nhãn, từng CR |

## Điều người chấm cần biết

- XML có định dạng CVAT for video 1.1 nhưng sinh từ `code/labtool.py`, không xuất từ CVAT. Vì vậy `session verify` để trống cột "Task tạo lúc".
- Nhãn đặt bằng keyframe trên ảnh có lưới 50 px rồi nội suy tuyến tính, sai số vị trí cỡ 5–10 px.
- Số trong `iaa_report.md`, `gold_report.md`, `prelabel_report.md` do script `svmlab` tính trên chính các XML này. Chúng không đo đồng thuận giữa người: ở v1 ba bản dùng chung một nguồn toạ độ nên F1 0,99–1,00 là hệ quả của cách làm.
- CR-01 và CR-02 ghi "đã duyệt" là do `ai-reviewer` duyệt. Chưa có xác nhận của Coach.
- Phiếu QC 2 kiểm trên ảnh 640×360 có vẽ nhãn, nên không xác nhận được sai số dưới 10 px.
- clip_164 gán thưa: mép vỉa ở góc cua f7–f29 chưa gán, vài track mở muộn (2 lỗi QCV-24 trong phiếu).
- Clip được cắt lại từ nguồn CC BY 3.0 bằng `code/get_clips.py`, chưa qua bước làm mờ mặt và biển số, nên không nằm trong repo.
- Không có `exit_ticket_retro.md`: phần tự chấm và retro phải do người viết. `TEAM.md` còn trống dòng "Level học" và "Hình thức".
