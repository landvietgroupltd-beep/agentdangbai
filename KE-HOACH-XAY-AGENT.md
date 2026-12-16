# Kế hoạch xây Agent Quản lý Kênh

## Agent này nằm ở đâu trong DNA Thu Thảo

- Thuộc **lớp 4 (AI Agent)**, luồng (b) AI.
- Gộp 3 vai:
  - **Agent Phân tích:** xu hướng, cảnh báo, dự báo. Luôn ghi giả định, độ tin cậy và nguồn.
  - **Phần duyệt của Agent Marketing:** nội dung công khai phải có người duyệt.
  - **Phần bình luận của Agent CSKH:** phân loại, soạn câu trả lời, không cam kết vượt chính sách.
- Dữ liệu agent tạo ra thuộc nhóm **Marketing**: bài đăng, KPI, lịch xuất bản.

## Agent làm việc với Studio Video thế nào

```
Studio Video (đã có)                      Agent Quản lý Kênh (mới – D:\Làm video AI 2)
ý tưởng → kịch bản → video → thumbnail    ① DUYỆT: đọc ket-qua/<run>/ → cổng + điểm + bản sửa
→ content → [anh bấm Duyệt và đăng] ───►  ② BÌNH LUẬN GHIM (đã duyệt cùng video)
                                           ③ THEO DÕI SỐ: +1h/+24h/+72h/+7d
                                           ④ BÌNH LUẬN: phân loại → soạn → anh duyệt → gửi
                                           ⑤ BÁO CÁO: sáng mỗi ngày + thứ Hai hằng tuần
ý tưởng tuần sau  ◄──── (anh duyệt) ────   ⑥ ĐỀ XUẤT: chủ đề thắng, bình luận hay, đối thủ, thời sự
```

## Các giai đoạn (mỗi giai đoạn nhỏ, chạy thử xong mới làm tiếp)

| Giai đoạn | Việc | Cần gì | Nghiệm thu |
|---|---|---|---|
| **0 – Chuyên gia** (14/12, xong) | Bộ kiến thức `kien-thuc/01–07`, chẩn đoán ban đầu, danh sách số liệu cần anh cung cấp | — | Anh đọc và chốt các quyết định |
| **1 – Làm tay có agent** (tuần 15–21/12) | Anh gõ yêu cầu trong Claude Code ở thư mục này: "duyệt video <run>", "báo cáo tuần", "soạn bình luận ghim". Agent nhập file Export, viết báo cáo, duyệt theo bộ tiêu chí | File Export (nhóm A trong `CAN-ANH-CUNG-CAP.md`) | Báo cáo tuần đầu đúng số liệu; anh đồng ý với ≥80% kết luận duyệt |
| **2 – Tự lấy số** (tuần 22–28/12) | Kết nối Graph API: tự lấy số liệu bài và page mỗi giờ, lưu SQLite, có bảng theo dõi | Meta App + token | Số lấy tự động khớp với Business Suite, sai lệch ≤5% |
| **3 – Bình luận** (tuần 29/12–04/01) | Đăng bình luận ghim đã duyệt; hàng chờ trả lời bình luận (anh duyệt trên app); tự ẩn spam theo luật anh duyệt; nhật ký mọi hành động | Quyền `pages_manage_engagement` | 100% bình luận được trả lời trong 2 giờ; 0 lần gửi khi chưa duyệt |
| **4 – Tự động có kiểm soát** (sau 08/01/2027) | Tự gửi nhóm trả lời an toàn (cảm ơn) theo mẫu đã duyệt, nếu 2 tuần liền anh duyệt mà không sửa ≥95%. Ý tưởng tuần gửi sang Studio Video | Đánh giá 30 ngày | Đạt mục tiêu ở file 06; không có cảnh báo vi phạm |

## Điểm kiểm soát (bắt buộc, theo DNA)

| Hành động | Ai quyết |
|---|---|
| Đăng video hoặc bài | **Anh** (giữ nguyên nút "Duyệt và đăng") |
| Đăng bình luận ghim | Anh duyệt cùng lúc với video |
| Trả lời bình luận | Anh duyệt. Riêng nhóm "cảm ơn" được tự gửi từ giai đoạn 4 |
| Trả lời câu hỏi về thú y, giá, mua hàng, khiếu nại, câu hỏi "có phải AI không" | **Luôn luôn là người duyệt** |
| Ẩn spam | Agent tự ẩn theo luật đã duyệt, có nhật ký, bỏ ẩn được |
| Xoá bình luận, chặn người dùng, nhắn tin riêng cho khách | **Anh** |
| Đổi giờ đăng, đổi config Studio Video | **Anh** |
| Seeding bằng tài khoản ảo, mua tương tác | **Không bao giờ** |

## Kỹ thuật (để chọn khi làm giai đoạn 2–3)

### Lấy số liệu

- **Dùng Graph API.** Các chỉ số cần lấy:
  - `post_total_media_view_unique`, `post_media_view`
  - `video_insights` của Reels
  - Từ năm 2026 Meta bỏ dần `impressions` và `reach`.
- **Không dùng tự động hoá trình duyệt** để lấy số. Lý do: nó dùng chung Cốc Cốc qua CDP cổng 9333 với Flow, nên làm hỏng việc đang tạo video. Trong CLAUDE.md của Studio Video, lỗi này đã gặp ngày 12/12.

### Bình luận

- Trả lời bình luận: `POST /{comment-id}/comments`.
- Ẩn bình luận: `POST /{comment-id}?is_hidden=true`.
- Webhook cần một địa chỉ HTTPS công khai, máy tại nhà không có. Vì vậy **hỏi định kỳ**:
  - Trong 3 giờ đầu sau khi đăng: 10–15 phút/lần.
  - Sau đó: 1 giờ/lần.

### Lưu trữ

- SQLite `du-lieu/kenh.db`, gồm các bảng: `bai_dang`, `so_lieu` (mỗi lần chụp số là 1 dòng), `binh_luan`, `hanh_dong` (nhật ký).
- Nối bài trên Facebook với thư mục video của Studio Video bằng **giờ đăng và dòng đầu caption**. Hiện `_facebook.json` chưa lưu ID bài; nên sửa để lưu thêm ID này.

### Giao diện

- Có 2 lựa chọn:
  - Thêm tab **"Quản lý kênh"** vào app Studio Video: anh quen dùng, chung một cửa sổ.
  - Hoặc làm trang riêng.
- Quyết định ở giai đoạn 2.
