# Cách đọc bộ mẫu này

Bộ mẫu cho thấy một gói nộp Day 20 trông ra sao và các tệp nối với nhau thế nào. Nó là mô phỏng (xem `README.md`), nên hãy học cách lập luận, đừng chép số hay nhãn.

## Thứ tự đọc (khoảng 20 phút)

| Bước | Mở tệp | Tìm gì |
|---|---|---|
| 1 | `guideline_v0.pdf` | 5 quy tắc, mỗi quy tắc có điều kiện, hành động, ngưỡng đo được |
| 2 | `iaa_report.md`, phần IAA v0 | F1 0,80 / 0,84 / 0,95 giữa ba cặp; lớp nào kéo F1 xuống |
| 3 | `edge_cases.csv` | 11 ca, mỗi ca có clip, frame, các lựa chọn, loại A/B/C và Rule ID |
| 4 | `cr_form.csv`, `changelog.md` | 5 CR: 2 duyệt, 1 từ chối, 2 chờ; chỉ CR đã duyệt mới vào changelog |
| 5 | `guideline_v1.md` | chỗ khác v0: R-TRK-04 sửa (CR-01), R-SIGN-01 mới (CR-02) |
| 6 | `iaa_report.md`, phần IAA v1 và "Phân tích bất đồng" | bất đồng nào hết, bất đồng nào còn (ID switch vẫn 1 ở hai cặp) |
| 7 | `qc2_sheet.csv`, `gold_report.md` | 83 nhãn kiểm, 2 lỗi chính (2,4%), 3 lỗi nhẹ, 2 ca mơ hồ |
| 8 | `decision.md` | vì sao ⏸ Hold chứ không ✓ Release hay ↻ Rework |
| 9 | `prelabel_report.md` | accept 0/11, delete 11/11 và lý do |
| 10 | `present.pdf` | 5 slide, slide nào cũng có số và nguồn số |

## Lần theo một Rule ID

Chọn `R-SIGN-01` rồi tìm nó trong mọi tệp. Bạn sẽ thấy cùng một mã ở: `edge_cases.csv` (EC-02, EC-08, EC-10, EC-11), `cr_form.csv` (CR-02), `changelog.md`, `guideline_v1.md` và phần phân tích của `iaa_report.md`. Bài nộp của bạn cũng phải lần được như vậy; một mã chỉ xuất hiện ở một tệp là dấu hiệu thiếu bước.

## Câu hỏi tự kiểm

1. α `traffic_sign.group` ở v0 là 0,320. Theo ngưỡng của lab, số này thuộc mức nào, và nguyên nhân nằm ở ca nào?
2. Ở v1, kappa `lane.style` ghi "không xác định". Vì sao không phải là 1,00?
3. CR-03 bị từ chối. Lý do từ chối dựa trên quy tắc nào đang có?
4. Lỗi chính là 2,4%, dưới ngưỡng 5%. Điều kiện nào trong luật quyết định khiến kết quả vẫn là Hold?
5. Pre-label có accept 0%. Hãy nêu hai lý do có số trong `prelabel_report.md`.
6. F1 ở v1 là 0,99–1,00. `README.md` nói gì về độ tin của số này?

## Bộ mẫu khác bài nộp thật ở đâu

Chạy `python -m svmlab.session verify ... --submission sample` sẽ báo các điểm sau, và đó là chủ ý:

- tiền tố tên tệp là `MAU`, không phải mã nhóm, nên bị báo sai tên và không được tính là export của nhóm;
- cột "Task tạo lúc" trống vì XML không xuất từ CVAT;
- thiếu `session.md` (nằm ở `submission/`) và `exit_ticket_retro.md` (tự đánh giá, phải do bạn viết).

Bài của bạn cần nhãn do chính nhóm gán trên CVAT trong buổi lab, CR do Coach duyệt, và số do script tính trên export của nhóm.
