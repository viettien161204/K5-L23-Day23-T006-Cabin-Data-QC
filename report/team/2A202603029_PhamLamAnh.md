# Báo cáo cá nhân · Day 23

MSSV: 2A202603029
Họ và tên: Phạm Lâm Anh
Tên nhóm: Nhóm T006

## Phần việc và bằng chứng

Mình phụ trách mảng DMS trong src/kiem_cabin.py, cụ thể là TODO-3 (đối chiếu hai chiều giữa bảng sự kiện events.csv và nhãn từng frame trong frames.csv, bổ sung bắt nhãn ngoài tập GIA_TRI và sự kiện chồng lấn) và TODO-4 (tính EAR theo ngưỡng trung vị từng clip). Bên cạnh đó, mình viết thêm phần nâng cao kiểm tra MAR và so sánh số sự kiện với kich_ban.csv. Sau khi có report của CAB-B01, mình kiểm tra lại dữ liệu DMS và xác nhận 6 issue từ I-013 đến I-018 trong ket-qua/issue_list.csv.

## Điều rút ra

Điểm quan trọng nhất mình rút ra ở phần DMS là không thể áp một ngưỡng EAR cứng 0.2 cho tất cả mọi người. Thực tế trên clip đeo kính cab_9002 ở lô luyện, EAR khi mở mắt chỉ quanh mức 0.21 nên ngưỡng cứng sẽ báo nhầm cả clip, trong khi lấy 45% trung vị mắt mở của chính clip đó vừa tránh được cờ nhầm vừa bắt chuẩn ca nhắm mắt thật bị ghi nhầm open như I-017 ở cab_1004. Mình cũng hiểu rõ hơn rằng cờ EAR chỉ là tín hiệu cảnh báo, vẫn cần mở video đối chiếu xem lỗi nằm ở nhãn eye hay do điểm landmark bị lóa kính.
