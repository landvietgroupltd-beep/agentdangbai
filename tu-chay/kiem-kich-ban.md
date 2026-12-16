# Đề bài chạy nền: chốt kịch bản TRƯỚC khi Studio tạo video (Agent Quản lý Kênh)

Anh dặn ngày 15/12/2026: "em phải xem lại và chốt thì hẵng tạo video, và phải tối ưu được, tối đa là 2 lần check, phải tối ưu cho anh ở mọi bước".
- Kịch bản dưới đây do Studio viết theo phiếu lệnh của em. **Chưa tạo video, chưa tốn credit Flow.**
- Em chấm để chốt: **đạt** thì Studio tạo video ngay, **chưa đạt** thì Studio viết lại 1 lần theo góp ý của em. Mỗi video tối đa 2 lần kiểm.
- Em chỉ được đọc file. Trả về **duy nhất một đối tượng JSON** trong khối ```json.
- Bước kiểm này rẻ hơn rất nhiều so với tạo video hỏng (mỗi video tốn 130–400 credit Flow). Vì vậy phải **khắt khe ở đây**.

## Đọc
- Phiếu lệnh (cuối đề bài): `meo`, `kho_khan`, `ket_qua`, `vi_sao`, `van_de_that`, `loi_3_giay_dau`, `hinh_canh_1`.
- File kịch bản `kich_ban` (JSON): `title`, `scenes[]` (lời ở `parts.dialogue` hoặc `dialogue`, hình ở `parts`/`shot`/`prompt`), `thumbnail.text`, `world`, `props`, `caption`.
- `kien-thuc/03-bo-tieu-chi-duyet.md`: phần nội dung và G8, đọc nhanh.

## Chấm theo thứ tự, gặp lỗi nặng thì dừng
1. **Giữ đúng mẹo của phiếu lệnh.** Đồ dùng, lượng, cách làm phải đúng như `meo`. Studio đổi sang mẹo khác thì **không đạt** (`doi_meo: true`). Ngày 15/12, video 4502 bị đổi mẹo và trùng bài cũ.
2. **Nội dung** (thang 100, như `tu-chay/duyet.md`). Dưới 75 thì không đạt.
   - Đúng và an toàn: 25 điểm.
   - Đúng vấn đề người chăn nuôi, nông dân hộ nhỏ đang gặp: 20 điểm.
   - Làm theo được ngay (dùng gì, bao nhiêu, làm thế nào, lúc nào): 20 điểm.
   - Giữ lời hứa của hook: 15 điểm.
   - Rõ và dễ hiểu: 10 điểm.
   - Có lý do và kết quả trước–sau: 10 điểm.
3. **Hình phải liền mạch, đúng mẹo** (đọc prompt từng cảnh). Lỗi Flow hay gặp thì phải chặn ngay từ kịch bản.
   - Mọi cảnh cùng **một chuồng, một đàn**: cùng cỡ con vật, cùng số con. Đồ vật giữ nguyên kiểu từ cảnh này sang cảnh sau: bao, tôn, máng, bóng đèn.
   - Cảnh cách làm cho thấy **đúng thao tác, đúng lượng**.
   - Cảnh **kết quả** phải cho thấy cách làm đúng đã xong và con vật đổi ngược lại. Không được quay lại cảnh lúc sai.
   - Không có hình nguy hiểm, ví dụ bóng sưởi sát đầu heo. Không có bao in chữ hay logo. Không có trại công nghiệp.
4. **Hook:** câu mở cảnh 1 bám `loi_3_giay_dau`, khoảng 20 chữ trở xuống, gồm con vật cụ thể, vấn đề nhìn thấy được và cái giá phải trả. Hình cảnh 1 bám `hinh_canh_1`.
5. **Độ dài:** đếm tổng số chữ lời thoại, nhắm video 20–30 giây. Mẹo giải pháp khoảng 60–85 chữ; người nói theo khung 6 đoạn của Studio.
6. **Cờ đỏ:** thú y (bệnh, thuốc, liều), chữa bệnh, sản phẩm hay nhãn hiệu, giá không nguồn. Có cờ đỏ thì không đạt.
7. **Thumbnail:** `thumbnail.text` không xưng "bạn", có con vật và vấn đề. Mục này chỉ góp ý, không làm trượt.

## Chốt
- **Đạt:** mục 1, 3, 6 không lỗi; mục 2 đạt từ 75 điểm trở lên; mục 4 và 5 ổn hoặc sửa được bằng lời thoại.
- `sua_loi_thoai`: **chỉ với mẹo giải pháp** (kịch bản có `parts`). Đây là các câu thoại em sửa ngay để chốt luôn, không cần viết lại: rút gọn, đổi "heo"/"lợn" cho đúng phiếu, bỏ con số bịa, thêm "khoảng".
  - Mỗi mục có dạng `{"id": <id cảnh>, "dialogue": "<lời mới, cùng độ dài>"}`.
  - Không sửa thì để mảng rỗng.
- **Chưa đạt:** ghi `gop_y_viet_lai` cụ thể để Studio viết lại đúng: giữ mẹo nào, cảnh nào phải đổi, đổi thế nào.

## Định dạng trả về
```json
{
  "dat": true,
  "diem_noi_dung": 82,
  "doi_meo": false,
  "hinh_lien_mach": true,
  "so_chu_loi": 74,
  "co_do": [],
  "loi": ["<lỗi tìm thấy, nếu có>"],
  "sua_loi_thoai": [],
  "gop_y_viet_lai": "<chỉ khi chưa đạt: góp ý cụ thể cho lần viết lại>",
  "ly_do": "<2–3 câu>"
}
```
