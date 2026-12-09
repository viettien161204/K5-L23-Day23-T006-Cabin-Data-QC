# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nhóm T006 (Nguyễn Viết Tiến, Phạm Lâm Anh, Phạm Thanh Tùng, Nguyễn Minh Đức, Lâm Trung Hiếu)
Ngày: 09/12/2026
Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng | 28 | 25 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame | 27 | 14 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn | 23 | 11 |
| Tổng cộng | 354 dòng / 8 clip / 40 ảnh | 78 | 50 |

Nhóm đã hoàn thiện đủ TODO-1 đến TODO-7 trong src/kiem_cabin.py và bổ sung thêm 4 nhóm quy tắc nâng cao (danh tính nâng cao, MAR và kịch bản, OMS nâng cao, vị trí Bài 3). Khi chạy đối chiếu trên lô luyện CAB-L01, script đạt Recall 100% (26/26) và Precision 89.7% cho phần bắt buộc, đồng thời bắt đủ 5/5 lỗi phần điểm cộng.

## 2. Người xem gì

Nhóm đã mở ảnh, video và các bảng hồ sơ để xác nhận 26 cờ, ghi chi tiết trong ket-qua/issue_list.csv. Cách chọn mẫu là lấy toàn bộ 11 cờ OMS mức cao mà script báo ra, cộng thêm 1 cờ OMS mức trung bình, 9 cờ DMS trải đều các lỗi sự kiện, EAR, Bài 3 và 5 cờ Hồ sơ đại diện cho từng nhóm lỗi.

Trong 26 cờ đã kiểm tay, có 25 cờ là lỗi thật và 1 cờ là ca hợp lệ (mã I-021, clip cab_1006 frame 122-188 bị cờ thu_tu_doc nhưng thực tế người tham gia đang ngửa đầu nhìn trần theo kịch bản DMS-06 trên camera táp-lô). Như vậy precision ước lượng trên tập mẫu đạt khoảng 96.2%.

Ngoài các mục bị gắn cờ, nhóm có kiểm tra ngẫu nhiên thêm 5 ảnh OMS (ảnh 1, 2, 4, 5, 6) và 2 clip DMS ở các đoạn không có cờ để xem máy có bỏ sót lỗi nặng nào không. Kết quả chưa phát hiện thêm lỗi nghiêm trọng, ước lượng tỷ lệ lỗi lọt mức cao dưới 5%.

## 3. Rủi ro đã biết (nói thật phần còn lọt)

Script hiện tại chủ yếu kiểm tra dựa trên cấu trúc nhãn và quan hệ hình học nên vẫn có những loại lỗi không tự phát hiện được. Chẳng hạn, nếu box người hoặc ghế trẻ em vẽ hơi lỏng nhưng vẫn nằm trong vùng ghế hợp lệ, hoặc người gán nhãn bỏ sót hẳn một đối tượng person/item ngoài khu vực ghế trẻ em, máy sẽ không báo. Tương tự, các nhãn hướng đầu (head) hay hướng nhìn (gaze) bị gán nhầm giữa trái và phải khi không gắn với sự kiện điện thoại cũng khó bắt bằng luật tự động.

Về phía các quy tắc nâng cao và phần còn báo nhầm, nhóm ghi nhận rõ một số giới hạn kèm ca đối chứng:
- Nhóm danh tính nâng cao đã bắt thêm được toạ độ không có chữ GPS (cab_2078.mp4) và biển số xe (cab_2276.mp4), đồng thời bỏ qua được ca đối chứng hợp lệ là dòng ghi chú "GPS tắt" trên lô luyện.
- Nhóm MAR và kịch bản bắt được đoạn cab_1008 frame 126-173 có MAR cao nhưng chưa gán yawn và 3 clip lệch số sự kiện so với kich_ban.csv; tuy nhiên quy tắc này vẫn dễ báo nhầm khi người nói chuyện há miệng to.
- Nhóm OMS nâng cao bắt được lỗi seat_theo_hong (ảnh 3, 15, 38), belt_khong_can_cu (ảnh 33) và ghe_tre_lech (ảnh 15). Riêng quy tắc ghe_tre_khong_tre báo 6 cờ mức thấp vì máy không tự phân biệt được ghế trẻ em trống hợp lệ (như ca đối chứng ở lô luyện) với ghế có trẻ nhưng quên gán nhãn, nên bắt buộc phải mở ảnh xem.
- Nhóm vị trí Bài 3 bắt được điểm ngoài hộp mặt (cab_1007 frame 90) và nhảy điểm (cab_1001 frame 180-181), nhưng nhay_diem đôi khi báo kèm ở hai đầu đoạn bị đảo trái/phải, còn thu_tu_doc báo cả ca hợp lệ ngửa đầu (I-021).

Ngoài ra, có 2 ca cờ thieu_mat_na ở ảnh 33 (I-007) và ảnh 38 (I-008) thực chất xuất phát từ lỗi gốc ở Bài 1 (gán belt=fastened khi bị che 2 vai và gán nhầm seat S4 thay vì S3), cần đọc chéo với các cờ nâng cao để sửa đúng chỗ.

## 4. Quyết định lô: Release / Hold / Rework

Quyết định của nhóm là HOLD & REWORK, tức là tạm giữ lô CAB-B01 và yêu cầu sửa xong các lỗi nghiêm trọng trước khi bàn giao.

Lý do chính là lô còn nhiều lỗi ảnh hưởng trực tiếp đến pháp lý, tính toàn vẹn tập test và chất lượng nhãn. Về hồ sơ, dữ liệu vẫn lộ họ tên thật trong tên file (I-022), lộ biển số và toạ độ GPS, có clip người thật thiếu phiếu đồng ý (I-023), đặc biệt là 5 clip dùng phiếu C021 đã rút đồng ý nhưng chưa xoá (I-024), cùng phiếu tick hộ (C045) và phiếu thiếu mục (C026). Về chia tập, có 3 ảnh synthetic lọt vào tập test (I-025) và người P002 bị rò rỉ ở cả train lẫn test (I-026). Về nhãn OMS và DMS, còn các lỗi nặng như trẻ em ở ghế lái (I-002), trùng ghế người lớn (I-001), thiếu thuộc tính belt (I-003), mặt nạ dây thiếu/trùng/phủ cổ tay (I-004 đến I-006), đảo L/R hoặc thiếu pose (I-009, I-011), cùng nhiều lỗi lệch sự kiện, ngược start/end, chồng lấn và thiếu skeleton Bài 3 (I-013 đến I-020).

Trước khi gửi cho khách hàng hoặc team model, cần hoàn tất các việc sau: xoá ngay 5 clip thuộc phiếu C021 đã rút và ghi log, tạm giữ các clip thiếu phiếu hoặc phiếu lỗi, ẩn danh lại tên file và xoá metadata GPS/biển số; đưa 3 ảnh synthetic ra khỏi tập test và gom toàn bộ clip của P002 về một tập duy nhất; sửa đủ 25 lỗi thật trong ket-qua/issue_list.csv rồi chạy lại src/kiem_cabin.py cho đến khi không còn cờ mức cao nào. Riêng 3 ô ma trận phủ còn thiếu (khau_trang|nang_gat mới 0/10, khau_trang|dem_ir 7/10 và khau_trang|ham 8/10) cần lên kế hoạch thu bổ sung ở đợt sau.
