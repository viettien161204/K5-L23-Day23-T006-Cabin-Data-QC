# Nhờ trợ lý AI viết quy tắc kiểm — Mẫu 4 phần (Day 23)

Nhóm chọn nhờ AI hỗ trợ viết phần TODO-4: đối chiếu chỉ số EAR theo từng clip với nhãn eye (mã quy tắc ear_vs_nhan).

## 1. Prompt gửi trợ lý AI

1. Dữ liệu vào: đọc từ dms/frames.csv (các cột clip, frame, eye, mouth, head, gaze, can_review; tốc độ 30 fps) và dms/face_points.csv (các cột clip, frame, point_id, x, y, occluded, outside). Trong src/cabin_chuan.py đã có sẵn hàm ear_mat(diem, mat) tính EAR trên 6/8 điểm cho mattrai (khoé 14-18, cặp đứng 15-21 và 17-19) và matphai (khoé 22-26, cặp đứng 23-29 và 25-27). Trong kiem_cabin.py có sẵn diem_dung_duoc(L, clip, frame) và gop_frame(frames).
2. Quy tắc (lấy từ guideline Day 21 và Day 23): không dùng ngưỡng cứng 0.2 cho mọi người vì người đeo kính có EAR lúc mở thấp hơn. Thay vào đó, tính mức mắt mở chuẩn của từng clip và từng mắt riêng biệt bằng trung vị (median) EAR ở các frame có eye=open của chính clip đó. Nếu xuất hiện đoạn liên tiếp từ 5 frame trở lên có eye=open nhưng EAR nhỏ hơn 45% mức mắt mở thì gắn cờ.
3. Kết quả ra: gọi hàm flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "tb", "DMS × Bài 3", chi_tiet) để xuất vào ket-qua/report_CAB-B01.csv đủ 7 cột theo chuẩn.
4. Ràng buộc: chỉ dùng thư viện chuẩn của Python (statistics, math), viết gọn dưới 20 dòng, không đọc ảnh hay video, và tuyệt đối không gửi ảnh mặt hay dữ liệu thật vào AI.

## 2. Kết quả thử trên 5 ca sai cố ý và 5 ca đúng

Trước khi đưa vào script chính, nhóm tạo bộ dữ liệu giả lập gồm 5 ca sai cố ý và 5 ca đúng để kiểm tra:

| Nhóm | STT | Mô tả ca thử | Kỳ vọng | Kết quả |
|---|---|---|---|---|
| Ca sai | 1 | Mắt thường (trung vị mở 0.30), 6 frame eye=open nhưng EAR mắt trái = 0.06 | 1 cờ | Đạt (1 cờ) |
| Ca sai | 2 | Mắt thường (trung vị mở 0.30), 10 frame eye=open nhưng EAR mắt phải = 0.08 | 1 cờ | Đạt (1 cờ) |
| Ca sai | 3 | Người đeo kính (trung vị mở 0.21), 8 frame eye=open nhưng EAR = 0.05 | 1 cờ | Đạt (1 cờ) |
| Ca sai | 4 | Ca sát biên: đúng 5 frame eye=open có EAR = 0.10 (< 45% của 0.28) | 1 cờ | Đạt (1 cờ) |
| Ca sai | 5 | Mắt bị lóa kính làm landmark sập 7 frame liên tiếp (EAR = 0.04) khi eye=open | 1 cờ | Đạt (1 cờ) |
| Ca đúng | 1 | Người đeo kính (trung vị mở 0.21), toàn bộ frame eye=open có EAR quanh 0.19-0.22 | 0 cờ | Đạt (0 cờ) |
| Ca đúng | 2 | Chớp mắt nhanh 3 frame (nhỏ hơn 5 frame) có EAR = 0.08 khi eye=open | 0 cờ | Đạt (0 cờ) |
| Ca đúng | 3 | Nhắm mắt thật 20 frame có EAR = 0.05 và đã gán đúng eye=closed | 0 cờ | Đạt (0 cờ) |
| Ca đúng | 4 | Mắt bị che 15 frame (EAR = 0.04) và nhãn đã ghi eye=occluded | 0 cờ | Đạt (0 cờ) |
| Ca đúng | 5 | Điểm mắt có outside=1 trong 12 frame nên ear_mat trả về None | 0 cờ | Đạt (0 cờ) |

## 3. Đánh giá và phần nhóm tự sửa

Code chạy qua đủ 5/5 ca sai và không báo nhầm ca nào trong 5 ca đúng. Khi chạy thử trên lô luyện CAB-L01, hàm bắt đúng lỗi nhãn mắt ở cab_9004 (frame 142-159) và không báo nhầm clip đeo kính cab_9002.

Ở bản code đầu tiên AI sinh ra, nhóm phát hiện hai điểm chưa ổn và đã tự sửa lại: thứ nhất là AI tính trung vị gộp chung cả hai mắt thay vì xét riêng mattrai và matphai; thứ hai là thiếu kiểm tra trường hợp danh sách ear_mo bị rỗng (khi clip không có frame eye=open), dễ gây lỗi StatisticsError khi gọi statistics.median.
