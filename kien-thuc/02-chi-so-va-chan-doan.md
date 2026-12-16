# 02 · Chỉ số và cách chẩn đoán video

## 1. Lấy số liệu ở đâu

**Giai đoạn 1 – làm tay (bắt đầu ngay):**
1. Vào Meta Business Suite → **Thông tin chi tiết** (Insights) → **Nội dung**.
2. Lọc Reels, chọn khoảng ngày.
3. Bấm **Xuất dữ liệu** (Export) để tải file CSV.
4. Bỏ file vào `du-lieu/xuat-business-suite/`.

**Giai đoạn 2 – tự động bằng Graph API:**
- Từ 2025–2026 Meta thay chỉ số "impressions" bằng "views" (lượt xem) và bỏ dần các chỉ số "reach" cũ.
- ⇒ **Không so 1-1 số theo cách đo mới với số cũ.**

**Mỗi con số phải ghi kèm 3 thứ:**
- Nguồn lấy số.
- Giờ lấy số.
- Lúc lấy, bài đã đăng được bao lâu.

## 2. Chỉ số gốc và chỉ số tự tính

| Chỉ số | Công thức | Cách đọc |
|---|---|---|
| Lượt xem | Số của Meta | Luôn so với **trung vị** của chính page đó |
| **x_trung_vị** | Lượt xem ÷ trung vị 20 bài gần nhất của cùng page | ≥3 là bài thắng; 1–3 là ổn; dưới 0,5 là bài thua |
| **Giữ 3 giây** | Lượt xem ≥3 giây ÷ lượt xem | Đo chất lượng hook và khung hình đầu |
| **Xem hết** | Thời gian xem trung bình ÷ độ dài video | Đo nhịp video và độ rõ của mẹo |
| Follow/1.000 view | Số theo dõi từ bài × 1.000 ÷ lượt xem | Video có làm người xem muốn theo dõi kênh không |
| Share/1.000 view | Số chia sẻ × 1.000 ÷ lượt xem | Mẹo có đáng gửi cho người khác không |
| Bình luận/1.000 view | Số bình luận × 1.000 ÷ lượt xem | Có thảo luận thật không |
| Lưu/1.000 view | Số lưu × 1.000 ÷ lượt xem | Mẹo có đáng giữ lại không |

## 3. Mốc hiện tại và mục tiêu

Mốc hiện tại lấy từ bảng Business Suite 90 ngày, đo ngày 09/12/2026.

| Chỉ số | Heo Khỏe | Nái Khỏe | Nuôi Heo Có Lãi | Mục tiêu đến 08/01/2027 |
|---|---|---|---|---|
| Trung vị lượt xem/bài | 720 | 129 | 233 | Gấp đôi |
| Giữ 3 giây | 45% | 44% | 40% | ≥50% |
| Xem hết | 54% | 29% | 34% | ≥50% |
| Người theo dõi | 182 | 106 | 7 | 1.000 / 500 / 150 |
| Bình luận/bài | ~0 | ~1 | 0 | ≥5 |

- **3 video hit là thước đo "thắng":**
  - Giữ 3 giây đạt 51–54%.
  - Xem hết đạt 63–75%.
  - Khoảng 1,8 lượt theo dõi trên 1.000 lượt xem.
- Meta không công bố mức chuẩn nào. Số chuẩn của blog bên ngoài chỉ để tham khảo.
- **So với chính mình là chuẩn nhất.**

## 4. Đọc số vào lúc nào

| Mốc thời gian | Xem gì | Làm gì |
|---|---|---|
| +1 giờ | Bình luận mới; tỷ lệ giữ 3 giây (nếu đã có số) | Trả lời bình luận. Giữ 3 giây dưới 30% thì ghi "hook yếu" |
| +24 giờ | x_trung_vị, giữ 3 giây, xem hết | Xếp bài vào nhóm: thắng / ổn / thua |
| +72 giờ | Toàn bộ chỉ số | Chốt kết quả bài, đưa vào báo cáo tuần |
| +7 ngày | Lượt theo dõi, lượt chia sẻ | Bài thắng thì làm phần 2 hoặc làm thành chuỗi (cùng page, hình mới, hook mới) |

## 5. Cây chẩn đoán

| Dấu hiệu | Nguyên nhân hay gặp | Cách sửa |
|---|---|---|
| Giữ 3 giây dưới 35% | Khung đầu không thấy vấn đề. Câu đầu vào chậm ("Nhà em…", "Hôm nay…"). Chữ hook hiện muộn | Khung đầu là lúc tệ nhất. Câu đầu nói hậu quả, tối đa 9 chữ. Chữ hook hiện từ giây 0 |
| Giữ 3 giây tốt nhưng xem hết dưới 35% | Đoạn giữa dài. Mẹo mơ hồ. Nhiều chữ. Video trên 30 giây | Cắt còn 16–25 giây. Chỉ 1 việc làm cụ thể. Đổi cảnh mỗi 2–3 giây |
| Giữ chân tốt nhưng lượt xem thấp | Chủ đề hẹp hoặc không đúng sở thích người xem. Bị giới hạn đề xuất (thiếu nhãn AI, trùng lặp, mồi tương tác). Page đang "nguội" | Kiểm Trạng thái tài khoản và nhãn AI. Chuyển sang nhóm chủ đề đã thắng |
| Lượt xem cao nhưng ít theo dõi (dưới 0,5/1.000) | Người xem không có lý do theo dõi: bài lạc vai kênh, không hứa có phần tiếp | Làm chuỗi "phần 1/2/3". Nhắc rõ kênh chuyên về gì |
| Lượt xem cao nhưng gần như không có bình luận | CTA kiểu mồi tương tác. Không có câu hỏi thật | Đặt câu hỏi người nuôi trả lời được. Ghim một bình luận gợi ý |
| Mọi bài của một page tụt hơn 70% so với trung vị, kéo dài từ 3 ngày | Page bị hạn chế đề xuất | Kiểm Trạng thái tài khoản, thông báo nhãn AI, cảnh báo bản quyền. Tạm dừng dạng video đang nghi vấn |
| Lượt xem tụt cùng lúc trên cả 3 page | Lỗi chung của hệ thống: mẫu video, CTA, nhạc, nhãn AI | Tìm thứ gì đã đổi trong 3 ngày gần nhất ở Studio Video |

## 6. Nguyên tắc đọc số để không kết luận sai

1. **Dùng trung vị, không dùng trung bình.** Chỉ một video 64.000 lượt xem đã đủ làm lệch số trung bình.
2. **So cùng loại:** cùng page, cùng khoảng độ dài, cùng tuần.
3. **Mỗi nhóm cần từ 6 bài trở lên mới kết luận.** Ít hơn thì ghi "tín hiệu sớm".
4. **Mỗi lần chỉ đổi một thứ.** Ví dụ: đang thử đổi giờ đăng thì giữ nguyên dạng video.
5. **Ghi độ tin cậy cho mỗi kết luận:**
   - Cao: từ 10 bài trở lên và chênh lệch từ 2 lần trở lên.
   - Trung bình: chênh lệch có nhưng ít bài hoặc chênh ít.
   - Thấp: chỉ là tín hiệu sớm.
6. **Video hit là ngoại lệ.** Học công thức của nó, nhưng không đặt chỉ tiêu theo nó.

---

## 7. Mẫu báo cáo tuần (làm vào sáng thứ Hai)

```
# Báo cáo tuần <từ ngày – đến ngày>
Nguồn: <file xuất / API>, lấy lúc <giờ>. Bài < 72 giờ: chưa tính.

## 1. Tổng quan 3 kênh
| Kênh | Bài | Trung vị view | Giữ 3s | Xem hết | Follow mới | Bình luận | So tuần trước |

## 2. Top 3 bài tốt nhất / 3 bài kém nhất (toàn hệ)
Mỗi bài ghi: x_trung_vị · hook · độ dài · giờ đăng · vì sao thắng/thua (theo cây chẩn đoán)

## 3. Điều học được (mỗi điều kèm độ tin cậy)
- Chủ đề nào lên · hook nào giữ chân · độ dài · giờ đăng

## 4. Sức khoẻ Page
Nhãn AI đủ chưa · Trạng thái tài khoản · bản quyền · bình luận tiêu cực

## 5. Kế hoạch tuần sau
- 10 ý tưởng ưu tiên (gắn page, lý do, nguồn: bài thắng/đối thủ/bình luận người xem)
- Thử nghiệm tuần này (1 thứ duy nhất)
- Việc anh cần duyệt
```
