# Báo cáo cá nhân · Day 23

MSSV: 2A202603159
Họ và tên: Phạm Thanh Tùng
Tên nhóm: Nhóm T006

## Phần việc và bằng chứng

Phần việc của mình là triển khai TODO-5 kiểm tra cấu trúc 50 điểm mặt Bài 3 (bắt trùng point_id, thiếu skeleton, điểm vừa occluded vừa outside, và đảo trái/phải theo ảnh) cùng phần nâng cao tuychon_bai3_vi_tri (điểm ngoài hộp mặt, nhảy điểm giữa hai frame liên tiếp và thứ tự dọc mắt-mũi-miệng). Ngoài ra, mình phụ trách hoàn thiện tài liệu ket-qua/prompt_ai.md với đầy đủ 4 phần prompt và bộ kiểm thử 5 ca sai, 5 ca đúng, đồng thời xác nhận 3 issue Bài 3 (I-019, I-020, I-021) trong ket-qua/issue_list.csv.

## Điều rút ra

Khi làm Bài 3, lỗi dễ nhầm nhất là quy ước trái/phải tính theo ảnh chứ không phải theo góc nhìn của tài xế, nên mattrai (14-21) luôn phải có hoành độ X nhỏ hơn matphai (22-29) như lỗi đã phát hiện ở cab_1002 (I-019). Một bài học nữa là không nên tin tuyệt đối vào cờ tự động mà sửa hàng loạt: ví dụ cờ thu_tu_doc ở cab_1006 frame 122-188 (I-021) sau khi kiểm tra kịch bản DMS-06 mới thấy là ca hợp lệ do tài xế ngửa đầu nhìn trần trên camera táp-lô.
