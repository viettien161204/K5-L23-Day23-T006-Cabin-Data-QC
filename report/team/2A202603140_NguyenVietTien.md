# Báo cáo cá nhân · Day 23

MSSV: 2A202603140
Họ và tên: Nguyễn Viết Tiến
Tên nhóm: Nhóm T006

## Phần việc và bằng chứng

Trong bài lab này, mình phụ trách cài đặt môi trường ảo Python, tích hợp toàn bộ các hàm kiểm tra vào src/kiem_cabin.py và chạy đối chiếu trên lô luyện CAB-L01 trước khi xuất kết quả chính thức ket-qua/report_CAB-B01.csv. Về phần code, mình viết TODO-1 (kiểm tra phiếu đồng ý), TODO-2 (kiểm tra chia tập và ma trận phủ) cùng phần nâng cao bắt danh tính (toạ độ không có chữ GPS, biển số xe và sửa regex để không bắt nhầm chuỗi "GPS tắt"). Sau khi chạy ra 78 cờ trên CAB-B01, mình kiểm tay lại các bảng manifest.csv, phieu_dong_y.csv, chia_tap.csv để lập 5 issue đại diện từ I-022 đến I-026 trong ket-qua/issue_list.csv và rà soát toàn bộ hồ sơ nộp của nhóm.

## Điều rút ra

Qua việc đối chiếu trên lô luyện, mình thấy lỗi rất dễ gặp ở phần hồ sơ là quên lọc source=real khi kiểm tra thiếu phiếu, dẫn đến việc script báo nhầm toàn bộ 21 dòng dữ liệu synthetic. Ngoài ra, những ghi chú kiểu "GPS tắt" không chứa toạ độ thật nhưng nếu viết regex quá rộng vẫn bị bắt nhầm. Với các lỗi nghiêm trọng như phiếu C021 đã rút đồng ý (I-024) hay người P002 xuất hiện ở cả train và test (I-026), cách xử lý đúng không phải là sửa qua loa mà phải tạm giữ lô để xoá dữ liệu vi phạm và chia lại tập sạch sẽ trước khi đưa vào huấn luyện.
