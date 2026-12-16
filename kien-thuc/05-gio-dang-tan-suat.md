# 05 · Giờ đăng, tần suất và lịch theo mùa

## 1. Nguyên tắc

**Với Reels, giờ đăng chỉ là yếu tố phụ.** Nội dung và 3 giây đầu mới là yếu tố chính.

Bằng chứng:
- **Đối thủ:** 184 reel hit của 37 kênh đối thủ (quét 08/12, mỗi reel cao gấp nhiều lần mức thường của kênh) **nằm rải rác ở mọi khung giờ** (Trung bình):

| Khung giờ | 0–5h | 5–9h | 9–11h | 11–14h | 14–17h | 17–19h | 19–22h | 22–24h |
|---|---|---|---|---|---|---|---|---|
| Số reel hit | 4 | 20 | 23 | 32 | 25 | 32 | 34 | 14 |

- **Kênh mình** (tính đến 09/12):
  - 3 video hit đăng lúc 07:19, 13:07 và 14:00.
  - Bài đăng 19:40–21:00 chưa bài nào vượt 1.000 lượt xem.
  - Mẫu còn ít và lẫn với yếu tố nội dung, nên **độ tin cậy Thấp**.

Giờ đăng chỉ ảnh hưởng tới:
- **Đợt người xem đầu tiên** (người theo dõi đang online).
- **Độ "mới":** Meta nói hơn 30% Reels được đề xuất là bài đăng trong ngày (Trung bình).

## 2. Giờ bắt đầu (giữ theo kế hoạch 09/12, sửa theo số liệu sau mỗi 2 tuần)

| Kênh | Giờ chính | Giờ phụ | Ghi chú |
|---|---|---|---|
| Heo Khỏe Mỗi Ngày | 07:15 | 13:30 | Kênh chủ lực, tối đa 2 bài/ngày |
| Nuôi Heo Có Lãi | 07:45 | — | 1 bài/ngày |
| Thu Thảo – Nái Khỏe Con Đông | 13:00 | — | 1 bài/ngày. Thứ 7 thêm bài hỏi đáp |

**Giả định về nhịp sống người nuôi heo** (Trung bình, cần kiểm bằng tab Đối tượng):
- 5:30–7:30: cho ăn sáng, xem điện thoại lúc nghỉ tay.
- 11:00–13:30: nghỉ trưa.
- 19:00–21:30: rảnh buổi tối.

**Luật đăng:**
- Các page cách nhau **ít nhất 30 phút**.
- **Không bao giờ 3 page đăng cùng một phút.** Ngày 10–12/12 đã xảy ra chuyện này.

## 3. Tần suất

- **1–2 bài/page/ngày**, toàn hệ tối đa 5 bài/ngày.
- Ngày 10–12/12 đang đăng khoảng 12 bài/ngày (3 bài/page/ngày), như vậy là quá dày. Lý do:
  - Tệp người xem "nuôi heo" nhỏ, nên cùng một nhóm người bị đề xuất nhiều video gần giống nhau.
  - Họ lướt qua nhanh, làm tín hiệu của cả page xấu đi.
  - Số video nhiều thì khó giữ chất lượng.
- **Cùng một chủ đề chỉ đăng 1 lần trong 7 ngày trên toàn hệ.** Ngoại lệ duy nhất: chuỗi có chủ đích trên cùng một page, ghi rõ "phần 2".
- Muốn dùng lại ý tưởng hay trên page khác: làm **video mới** (hình mới, hook mới, góc nhìn hợp vai page đó) và đăng cách bài cũ ít nhất 7 ngày.
- Sức làm video dư ra thì dồn vào **chất lượng**: hook, video người thật, trả lời bình luận.

## 4. Cách thử giờ đăng (mỗi lần chỉ thử một thứ)

1. Mỗi page chọn 2 khung giờ cần so, ví dụ 07:15 và 11:45.
2. Đăng xen kẽ trong 2 tuần. Dạng video giữ nguyên, chủ đề ngang nhau.
3. Đo x_trung_vị sau 24 giờ. Mỗi khung cần **từ 6 bài trở lên** mới so.
4. Khung nào thắng rõ (gấp 1,5 lần trở lên, từ 6 bài) thì đổi giờ trong `facebook.pages[].times` bên Studio Video. **Anh duyệt** trước khi đổi.

## 5. Lịch nội dung theo mùa (miền Bắc; khi biết người xem ở vùng nào thì chỉnh lại)

| Thời điểm | Chủ đề nên có |
|---|---|
| **12/2026 – 01/2027 (rét)** | Rét đậm, rét hại: giữ ấm ổ đẻ, heo con tiêu chảy khi trời chuyển rét, lót chuồng, nước uống ấm, che gió lùa |
| **Trước Tết Đinh Mùi (Tết khoảng 06/02/2027)** | Vỗ béo bán Tết, chọn ngày xuất chuồng, giữ heo không hao cân khi vận chuyển, giá heo cuối năm (**kiểm số trước khi đăng**) |
| **Sau Tết** | Tái đàn, chọn giống, vệ sinh chuồng trước khi nhập heo mới |
| **03 – 04 (nồm ẩm)** | Chuồng ẩm ướt, nấm mốc trong cám, heo ho |
| **05 – 08 (nóng)** | Chống nóng cho nái, cho uống đủ nước, rau và quả mát. Lưu ý: miền Nam có thể nóng sớm hơn |

`tools/thoi_su.py` bên Studio Video đã tự lấy bản tin chăn nuôi (dịch bệnh, giá, thời tiết). Agent dùng bản tin này để **chọn chủ đề cho tuần**.
