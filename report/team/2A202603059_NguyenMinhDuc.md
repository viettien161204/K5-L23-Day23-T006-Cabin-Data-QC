# Báo cáo cá nhân · Day 23

MSSV: 2A202603059
Họ và tên: Nguyễn Minh Đức
Tên nhóm: Nhóm T006

## Phần việc và bằng chứng

TODO-6 kiểm tra mặt nạ dây an toàn Bài 2 trong src/kiem\_cabin.py, dùng PIL và numpy để vẽ polygon ra ảnh nhị phân rồi kiểm tra các lỗi thiếu mặt nạ diagonal, mặt nạ phủ lên cổ tay Visible và hai mặt nạ trùng nhau quá 30% diện tích. Mình cũng viết thêm phần nâng cao tuychon\_oms\_nang\_cao (seat theo hông, belt không căn cứ, ghế trẻ em lệch hoặc không có trẻ) và trực tiếp kiểm tra, xác nhận toàn bộ 8 cờ OMS mức cao của Bài 1 và Bài 2 (từ I-001 đến I-008) trong ket-qua/issue\_list.csv.

## Điều rút ra

khi kiểm tay các cờ OMS là nhiều lúc cờ báo ở Bài 2 nhưng nguyên nhân gốc lại nằm ở Bài 1. Cụ thể trên lô CAB-B01, ảnh 33 (I-007) bị báo thiếu mặt nạ dây chéo nhưng thực chất do người ngồi bị che hai vai mà vẫn gán belt=fastened thay vì unknown; còn ảnh 38 (I-008) bị báo thiếu mặt nạ ở S4 chỉ vì người đó ngồi S3 nhưng bị gán nhầm seat=S4. Việc kết hợp cờ Bài 2 với các quy tắc nâng cao như belt\_khong\_can\_cu và seat\_theo\_hong giúp tìm ra đúng chỗ cần sửa thay vì vẽ thêm mặt nạ sai.

