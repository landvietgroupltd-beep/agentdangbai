# 03 · Bộ tiêu chí duyệt video, thumbnail và content

Mỗi video trước khi đăng phải qua 3 phần duyệt, theo đúng thứ tự:
1. **Cổng bắt buộc.** Trượt 1 cổng là chưa được đăng.
2. **Chấm điểm** trên thang 100.
3. **Gợi ý sửa cụ thể.**

Em chỉ **đề xuất**: DUYỆT, SỬA hoặc LÀM LẠI. **Anh là người bấm "Duyệt và đăng".**

> **Từ 15/12/2026, với video do em ra lệnh:** em tự duyệt và tự hẹn giờ đăng qua `tools/dieu_phoi.py`, theo đề bài `tu-chay/duyet.md`.
> - Ngưỡng: ≥ 75 điểm sau khi viết lại caption, điểm video ≥ 70, không cờ đỏ.
> - **G1 (nhãn AI) và G5 (câu kêu gọi bình luận và theo dõi của Studio)** không đánh trượt, vì đó là quyết định của anh ngày 14/12. Các mồi tương tác khác vẫn trượt.

**Nguồn để duyệt** (trong thư mục `ket-qua/<run>/` của Studio Video):
- Lưới khung hình: `_soat/content-sheet.jpg` và `_soat/*`
- Kịch bản: `kich-ban/<plan>.json`
- Content: `*-content-facebook.txt`
- Thumbnail: `*-thumbnail.jpg`
- Nhật ký: `log.json` (chứa kết quả soát hình và soát lời)
- Lịch sử đăng: `du-lieu/lich-su-dang-*.csv` (dùng để kiểm trùng)

---

## A. Cổng bắt buộc (cả 3 phần)

| # | Cổng | Trượt khi | Xử lý |
|---|---|---|---|
| G1 | **Nhãn AI** | Gói đăng không ghi bật nhãn AI | Bắt buộc bật nhãn khi đăng |
| G2 | **Thú y** | Video có chẩn đoán bệnh, tên thuốc, liều, lịch tiêm, phác đồ, hoặc nói "chữa/trị/khỏi bệnh" | Ghi ⚠ CẦN BÁC SĨ THÚ Y DUYỆT. Chưa có duyệt thì không đăng |
| G3 | **Tuyên bố sản phẩm** | Nêu tên hoặc nhãn hiệu sản phẩm, hứa công dụng vượt nhãn; quảng cáo không ghi rõ là quảng cáo | Bỏ đi, hoặc ghi rõ "quảng cáo" và nói đúng nhãn |
| G4 | **Lỗi hình nặng** | Tay dị dạng, đổi mặt, đồ vật tự hiện, chữ lạ trên hình, xuyên vật; cảnh chốt bị đặt trong trại công nghiệp | Làm lại cảnh đó (dùng kết quả `soat_hinh`) |
| G5 | **Mồi tương tác** | Lời nói, caption hoặc chữ trên hình có câu xin bình luận một chữ cố định ("bình luận 'mẹo hay'"), "thả tim", "chia sẻ ngay", "tag bạn bè" | Thay bằng câu hỏi thật (xem file 04) |
| G6 | **Trùng chủ đề** | Cùng chủ đề hoặc cùng mẹo đã đăng trên **bất kỳ page nào trong 3 page** trong 7 ngày gần nhất | Lùi lịch đăng, hoặc đổi sang góc khác thật sự |
| G7 | **Đúng vai kênh** | Chủ đề không nằm trong danh sách được phép của page đó (file 06) | Chuyển sang page đúng vai |
| G8 | **Đúng sự thật** | Con số phi thực tế, ví dụ "5 tháng 300 kg" hay "tăng 3 cân/ngày"; dọa quá mức hậu quả thật | Sửa con số, nói thận trọng ("khoảng", "có thể") |

---

## B. Chấm điểm VIDEO (100 điểm)

| Hạng mục | Điểm | Đạt đủ điểm khi |
|---|---|---|
| **Hook 0–3 giây** | 25 | Khung đầu cho thấy ngay vấn đề, cận con vật lúc tệ nhất. Câu đầu nói hậu quả hoặc cấp bách, tối đa 9–12 chữ, không mở bằng "Nhà em / Hôm nay / Bà con ơi". Chữ hook hiện trên hình từ giây 0 |
| **Mẹo rõ, dễ làm** | 20 | Đúng 1 việc làm cụ thể: dùng gì, bao nhiêu, làm thế nào, bao lâu 1 lần. Đồ có sẵn ở nhà, tối đa 3 thao tác. Nông dân xem xong kể lại được |
| **Kết quả nhìn thấy được** | 15 | Chính con vật ở cảnh vấn đề thay đổi rõ (trước → sau), quay cận |
| **Nhịp và độ dài** | 10 | 16–25 giây (tối đa 30 giây nếu thật sự cần). Không có khoảng chết. Đổi hình mỗi 2–3 giây. Lời khớp hình |
| **Chất lượng hình** | 10 | Video 1080p. Một bối cảnh xuyên suốt. Con vật cử động tự nhiên. Không lỗi AI |
| **Tin cậy** | 10 | Con số hợp lý. Lời nói thận trọng. Bài sức khoẻ có câu nhắc hỏi bác sĩ thú y. Không phóng đại |
| **CTA và cộng đồng** | 10 | Có câu hỏi thật hợp chủ đề. Hứa có phần sau hoặc chuỗi bài. Có lý do để theo dõi kênh |

**Kết luận theo điểm:**
- **Từ 75 điểm trở lên → DUYỆT.**
- **60–74 điểm → SỬA.** Em ghi rõ sửa gì; sửa nhẹ (caption, thumbnail) thì em viết sẵn bản sửa.
- **Dưới 60 điểm → LÀM LẠI.**

---

## C. Chấm điểm THUMBNAIL (100 điểm)

**Thumbnail dùng ở đâu:**
- Trên Reels, video tự phát nên **khung hình đầu quan trọng hơn thumbnail**.
- Thumbnail hiện ở tab Reels của page, khi tìm kiếm, khi có người chia sẻ, và ở một số chỗ gợi ý.

**Bài học từ đối thủ 200 nghìn lượt xem** (Nuôi Lợn Khéo, xem file 07):
- Chữ nằm ở **1/3 trên** của ảnh.
- Phần giữa ảnh để **chủ thể hiện rõ**: con heo, vấn đề, kết quả.
- Có ô tròn nguyên liệu với dấu "+" và con số.
- Chữ 2–3 dòng, tô nhiều màu nổi bật.

| Hạng mục | Điểm | Đạt đủ điểm khi |
|---|---|---|
| Thấy rõ vấn đề hoặc kết quả | 30 | Con heo hoặc triệu chứng hoặc kết quả chiếm phần lớn khung, **không bị khối chữ che** |
| Chữ cụ thể | 25 | Từ 8 chữ trở xuống. Nêu đúng vấn đề, con số hoặc kết quả trong video. Không lặp khuôn "Bạn đã bỏ qua thứ này!" |
| Dễ đọc khi thu nhỏ | 15 | Thu ảnh còn 1/4 kích thước vẫn đọc được. Chữ tương phản mạnh với nền |
| Đúng giọng kênh | 10 | Xưng hô "anh chị / cả nhà", không dùng "bạn". Không có "Bà con ơi". Giữ nhãn THU THẢO |
| Gây tò mò mà không lừa | 10 | Thứ hứa trên ảnh có thật trong video |
| Vùng an toàn | 10 | Chữ không nằm ở 20% dưới cùng và 15% bên phải (chỗ nút và caption của Reels đè lên). Trên ảnh không lặp 2 hình chị Thảo |

Kết luận theo điểm: giống phần video (từ 75 điểm là duyệt).

---

## D. Chấm điểm CONTENT / CAPTION (100 điểm)

| Hạng mục | Điểm | Đạt đủ điểm khi |
|---|---|---|
| **Dòng đầu** (khoảng 80–125 ký tự, phần hiện ra trước chữ "Xem thêm") | 25 | Nêu vấn đề cụ thể và lợi ích cụ thể. Có từ khoá người nuôi hay tìm, ví dụ "heo nái bỏ ăn" |
| **Có giá trị ngay trong caption** | 20 | Tóm tắt mẹo: đồ gì, bao nhiêu, làm sao. Không giấu đáp án hoàn toàn. Mục đích: người xem lưu lại và chia sẻ được |
| **Câu hỏi thật** | 20 | 1 câu hỏi người nuôi trả lời được bằng kinh nghiệm hoặc số liệu của nhà họ |
| **Khác bài trước** | 15 | Không lặp khuôn của 10 caption gần nhất (cùng câu mở, cùng emoji 😱, cùng "Đáp án trong video 👇") |
| **Giọng kênh** | 10 | "Em" nói với "anh chị / cả nhà", giọng Bắc, giản dị. Ít emoji, tối đa 2–3 cái |
| **Hashtag và từ khoá** | 10 | 3–5 hashtag đúng chủ đề, có 1 hashtag thương hiệu. Có từ khoá tìm kiếm trong câu |

**Câu nhắc thú y** (bắt buộc khi bài nói về sức khoẻ): "Mẹo hỗ trợ chăm sóc, heo có dấu hiệu bệnh anh chị nhờ bác sĩ thú y xem trực tiếp nhé."

---

## E. Kết quả duyệt (ghi ra file `bao-cao/duyet/<run>.json`)

```json
{
  "run": "y-tuong-...-fa0e_20261214_1025",
  "page_de_xuat": "Thu Thảo - Nái Khỏe Con Đông",
  "ket_luan": "DUYET | SUA | LAM_LAI",
  "cong": {"G1": "dat", "G2": "can_bac_si", "G5": "truot: lời CTA cảnh 4 có 'thả tim'", "...": "..."},
  "diem": {"video": 78, "thumbnail": 62, "content": 70},
  "loi": [
    {"phan": "thumbnail", "muc": "chu_cu_the", "van_de": "...", "sua": "..."}
  ],
  "ban_sua": {
    "caption": "…(bản viết lại hoàn chỉnh)…",
    "chu_thumbnail": "…",
    "binh_luan_ghim": "…"
  },
  "trung_lap": ["0c3f (12/12, Nuôi Heo Có Lãi) – cùng chủ đề sắn"],
  "do_tin_cay": "Trung bình – chưa xem video gốc, chỉ xem lưới khung",
  "nguoi_duyet_cuoi": "anh"
}
```

## F. Ví dụ áp dụng: viết lại theo tiêu chí

**Caption gốc (f949):**
"Thứ giúp bớt tiền cám chưa chắc đã phải mua ngoài đại lý! 😱 … Em cho thêm 1 thứ mọc sẵn ngoài bờ ao … Đáp án ngay trong video 👇 Thấy mẹo hay thì bình luận "mẹo hay"…"

**Bản đạt chuẩn:**
```
4 con heo ăn hết bao cám 25 cân trong 3 ngày? Thêm rau muống bờ ao vào chậu cám, cả tháng đỡ gần 1 bao.
Cách làm: rau muống rửa sạch, thái ngắn, trộn khoảng 1 phần rau 3 phần cám, cho ăn ngay trong ngày.
Nhà mình đang trộn rau gì vào cám cho heo? Kể em nghe với, em làm video tiếp theo ạ.
#BaTrumChanNuoi #NuoiHeoCoLai #TietKiemCam #ChanNuoiHeo
```
Lưu ý: tỷ lệ trộn trong ví dụ trên là minh hoạ. Khi viết thật, **lấy đúng số trong kịch bản đã duyệt**.

**Chữ thumbnail:**
- Gốc: "Bao cám 3 ngày hết? Bạn đã bỏ qua thứ này!"
- Đề xuất: "**Bao cám 3 ngày hết** → thêm **rau muống** đỡ 1 bao/tháng"
- Đặt chữ ở 1/3 trên. Phần giữa ảnh để thấy đàn heo chen ăn.
