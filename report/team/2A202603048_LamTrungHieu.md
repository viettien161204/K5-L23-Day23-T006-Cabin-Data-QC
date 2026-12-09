# Báo cáo cá nhân · Day 23

MSSV: 2A202603048
Họ và tên: Lâm Trung Hiếu
Tên nhóm: Nhóm T006

## Phần việc và bằng chứng

Mình phụ trách TODO-7 kiểm tra bộ 17 điểm Human Pose Bài 4 (bắt person thiếu pose, điểm vừa occluded vừa outside, dưới 6 điểm Visible mà thiếu UNCERTAIN_SCOPE khi còn mốc đầu, và đảo L/R ở vai 6/7 hoặc hông 12/13) và xác nhận 4 issue Bài 4 từ I-009 đến I-012 trong ket-qua/issue_list.csv. Sau khi cả nhóm hoàn tất kiểm cờ, mình tổng hợp số liệu quét, phần kiểm tay ngoài cờ, đánh giá rủi ro và viết Ô 4 cùng quyết định HOLD & REWORK trong report/team/group_report.md.

## Điều rút ra

Trong Bài 4, quy tắc kiểm tra đảo L/R chỉ nên áp dụng cho cặp vai (6/7) và cặp hông (12/13) chứ không được áp cho cổ tay (10/11), vì hành khách khoanh tay là tư thế hoàn toàn hợp lệ. Khi tổng hợp Ô 4, mình cũng thấy rõ giới hạn của việc quét tự động: script lọc rất nhanh 78 cờ trên toàn lô nhưng không thể phát hiện các lỗi như box vẽ hơi lỏng hay bỏ sót hẳn một đối tượng không nằm trong ghế trẻ em, vì vậy bước lấy mẫu kiểm tay ngoài cờ vẫn rất cần thiết trước khi chốt quyết định bàn giao.
