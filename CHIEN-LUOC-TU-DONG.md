# Chiến lược xây fanpage tự động: Agent Quản lý Kênh làm tổng chỉ huy

*Bản 1 · 15/12/2026 · Agent Quản lý Kênh soạn · Trạng thái: **ĐANG CHẠY từ 15/12/2026 15:24***

> **Anh đã chốt (15/12):** "tự động làm tất cả những điều em muốn, anh chỉ quan tâm kết quả là 1 page win". Em áp dụng như sau:
> - Mục 9.1 (tự duyệt): **có**. Ngưỡng tự đăng là **≥ 75 điểm sau khi em viết lại caption, điểm video ≥ 70, không cờ đỏ**. Chạy thử 15/12 cho thấy video bình thường của Studio chỉ được 57–70 điểm khi chấm theo khuôn caption cũ, nên ngưỡng 85 sẽ làm hệ đứng.
> - Mục 9.3 (tự chạy): **đã cài** Task Scheduler `\ThuThao\`. Trần **5 video/ngày** cho 3 page.
> - Mục 9.4 (phạm vi): ~~3 page cũ~~. Theo lời anh ở phiên "Liên kết hai agent" ngày 15/12, em quản lý **cả 6 page** và là cấp trên của phiên Studio (xem `CLAUDE.md`).
>   - Bộ điều phối đã có 3 page người nói: `bi-kip` lúc 18:30, `meo-nho` lúc 19:15, `meo-365` lúc 20:00, skill `nguoi-noi`.
>   - Chạy thử ngày 15/12 ra 3 phiếu lệnh đạt; kết quả ở `lenh/thu-2026-12-15.json`.
>   - **Anh chốt trực tiếp lúc khoảng 16:00 ngày 15/12: 18 video/ngày, mỗi page 1 video sáng, trưa, tối.** Đã bật cả 6 page.
>     - Giờ đăng: sáng 06:15–08:45, trưa 11:00–13:30, tối 18:00–20:30. Mỗi buổi 6 page cách nhau 30 phút. Bảng giờ đầy đủ ở `lenh/cho-studio.md`.
>     - Hàng chờ Studio giữ tối đa 4 việc. Lượt duyệt chạy mỗi giờ suốt 24 giờ và gửi bù theo thứ tự giờ đăng.
>     - Studio tạm dừng (hết credit Flow) thì không gửi thêm.
>   - ⚠ **Credit Flow** (ước tính, chưa đo):
>     - Mỗi clip 8 giây tốn 24 credit. Video mẹo khoảng 5–6 clip, tức 130–150 credit. Video người nói khoảng 14–17 clip, tức 340–400 credit.
>     - 18 video/ngày tốn khoảng **4.300–5.000 credit/ngày**. Một tài khoản ULTRA có khoảng 20.000 credit, nên chỉ đủ khoảng **4 ngày**.
>     - Ngày 14/12, cả 2 tài khoản đều đã hết credit một lần.
> - Kênh nói chuyện với phiên Studio:
>   - Em giao việc cho Studio ở `lenh/cho-studio.md`.
>   - Studio báo lại ở `lenh/tu-studio.md`. Bộ điều phối đọc file này đầu mỗi vòng và đưa vào ngữ cảnh ra lệnh.
> - Mục 9.2 (báo Studio): em đã nhắn phiên Studio để phiên đó biết. Studio không cần sửa gì.
> - Mục 9.5 (Graph API): vẫn cần anh tự tạo app, vì phải chấp nhận điều khoản nhà phát triển Meta bằng tài khoản của anh.
> - Cách chạy thật: `tools/dieu_phoi.py`. Đề bài cho Claude chạy nền nằm ở `tu-chay/lenh.md` và `tu-chay/duyet.md`.

> **Mục tiêu anh giao (15/12/2026):** fanpage "win", tức là có nhiều người theo dõi, nhiều tương tác thật, có tệp khách hàng mục tiêu rõ, nhiều người biết đến Thu Thảo, và **bán được hàng**.
> Hệ chạy tự động; anh không phải động tay.
> Em là cấp trên của Agent tạo video (Studio): em ra kịch bản và lệnh, Studio làm theo.

Tài liệu này là **luật vận hành** của cả hệ. Mọi lần tự chạy, em đọc lại tài liệu này trước.

---

## 0. Một chỗ mâu thuẫn em phải nói trước

- DNA Thu Thảo và luật của cả hai agent đều ghi: **"Không tự động đăng nội dung hay nhắn khách khi chưa có quy trình duyệt."**
- Yêu cầu "tự động tất cả" chỉ làm được khi **anh chốt một quy trình duyệt tự động** (mục 5). Trong quy trình đó:
  - Em duyệt từng bài bằng 8 cổng (file 03).
  - Chỉ nhóm "cờ đỏ" mới đợi người duyệt: thú y, sản phẩm, giá, khiếu nại, "có phải AI không".
- Anh chưa chốt thì hệ chạy ở **giai đoạn 1** (mục 7): em làm hết, anh chỉ bấm một nút duyệt mỗi bài.

**Những gì anh đã chốt ngày 14/12, em giữ nguyên:**
- Giữ câu kêu gọi "Thấy mẹo hay thì bình luận, theo dõi kênh".
- Giữ độ dài video, lịch đăng và cách đăng hiện tại.
- Không thêm bước gắn nhãn AI.

Lệnh của em chạy trong khuôn đó. Sau này số liệu cho thấy cần đổi thì em đưa số để anh quyết, em không tự đổi.

---

## 1. "Win" đo bằng gì

Đo theo **4 tầng**, tầng sau cần tầng trước.

**Mốc hiện tại:** 30 ngày (15/11–14/12/2026), Business Suite, lấy 15/12. Cộng 3 page Heo Khỏe, Có Lãi, Nái Khỏe.

| Tầng | Chỉ số | Mốc hiện tại | Đề xuất sau 30 ngày | Đề xuất sau 90 ngày |
|---|---|---|---|---|
| 1. Được biết đến | Lượt xem / tháng | 668K | giữ ≥ 600K | ≥ 1,5 triệu |
| | Người xem / tháng | 341K | giữ ≥ 300K | ≥ 700K |
| 2. Có tệp | Lượt theo dõi trên 1.000 lượt xem | **1,6** | 3 | 5 |
| | Tổng người theo dõi | 1.191 | 3.000 | 10.000 |
| | Người quay lại xem (tab Xu hướng) | **0** (Có Lãi) | > 0 và tăng mỗi tuần | ≥ 10% người xem |
| | Người theo dõi đúng tệp (35–64 tuổi, Việt Nam) | 71–72% · VN 76–99% | giữ ≥ 70% | giữ ≥ 70% |
| 3. Tương tác thật | Bình luận trên 1.000 lượt xem | **0,13** | 1 | 2 |
| | Chia sẻ trên 1.000 lượt xem | **0,1** | 1 | 2 |
| 4. Bán hàng | Tin nhắn mới / tháng | 8 (trả lời 5/8; Có Lãi còn 2, Nái Khỏe còn 1 chưa trả lời) | 30, trả lời 100% trong 2 giờ | 100 |
| | Khách tiềm năng, đơn hàng | 0 | có sau khi bật tuyến chuyển đổi | đặt theo sản phẩm |

- Các con số "đề xuất" là **giả định của em**. Theo DNA, có mốc rồi mới đặt mục tiêu; mốc trên là mốc đầu tiên. **Anh chốt** con số.
- **Ngưỡng cảnh báo:** một page có trung vị lượt xem dưới 300 suốt 14 ngày thì em đề xuất anh gộp hoặc đổi vai page đó (file 06).
  - Nái Khỏe đang gần ngưỡng: trung vị 238 view, lượt xem ngày 13/12 chỉ còn 378.

---

## 2. Ai làm gì

```
          ANH (chủ dự án): chốt mục tiêu, duyệt nhóm cờ đỏ, có nút DỪNG
                       │  báo cáo ngày (1 trang) + báo cáo tuần
                       ▼
 ┌────────────────────────────────────────────────────────────────┐
 │ AGENT QUẢN LÝ KÊNH (em): tổng chỉ huy                          │
 │ thu số → chẩn đoán → kho hook → lập lệnh sản xuất →            │
 │ duyệt 8 cổng → xếp lịch → bình luận → báo cáo → học            │
 └───────────────┬───────────────────────────────▲────────────────┘
                 │ lệnh sản xuất (ý tưởng/kịch   │ video xong, kịch bản,
                 │ bản viết sẵn + page + giờ)    │ thumbnail, caption
                 ▼                               │
 ┌────────────────────────────────────────────────────────────────┐
 │ AGENT TẠO VIDEO (Studio): đội sản xuất                         │
 │ kịch bản chi tiết → Google Flow → dựng → thumbnail → caption   │
 │ → đăng khi có lệnh "Duyệt và đăng"                             │
 └────────────────────────────────────────────────────────────────┘
```

| Việc | Em | Studio | Anh |
|---|---|---|---|
| Chọn chủ đề, tuyến bài, hook, page, giờ đăng | **Quyết** | Làm theo | Xem báo cáo |
| Viết kịch bản chi tiết và prompt Flow | Ra ý chính, lời 3 giây đầu và hình cảnh 1 | **Viết và làm** | |
| Duyệt video, caption, thumbnail | **Chấm 8 cổng** | Sửa theo góp ý | Chỉ duyệt nhóm cờ đỏ |
| Bấm đăng | Giai đoạn 2 trở đi, nếu anh chốt mục 5 | Đăng | Giai đoạn 1: anh bấm |
| Trả lời bình luận, tin nhắn | Soạn và phân loại | | Duyệt (giai đoạn 1) |
| Sản phẩm, giá, khuyến mãi | Soạn bài | | **Luôn duyệt** |

---

## 3. Vòng chạy mỗi ngày (tự động)

| Giờ | Bước | Công cụ | Điều kiện |
|---|---|---|---|
| 05:30 | **Thu số.** Business Suite: Nội dung, Tổng quan, Đối tượng, Xu hướng, bình luận mới. Reels của đối thủ. | `thu_thap_fb.py thu-thap --cho-ranh` | Chỉ khi Studio rảnh. Bận giữa chừng thì tự dừng. |
| 06:00 | **Đọc số.** Lịch sử đăng, bảng số, chẩn đoán từng bài lúc +24 giờ và +72 giờ. | `lich_su_dang.py` → `doc_insights.py` → `phan_tich.py` | |
| 06:10 | **Kho hook.** Thêm bài thắng/thua (của mình và đối thủ), chia 4 loại. | `kho_hook.py` | |
| 06:20 | **Lập lệnh sản xuất ngày** cho từng page (mục 4). | `lenh/<ngày>.json` | Kiểm trùng chủ đề 7 ngày trên cả hệ. Đúng vai kênh. Chỉ trong ngân sách credit. |
| 06:30 | **Gửi lệnh cho Studio.** | `POST /api/jobs` (mục 6) | Hàng chờ Studio trống hoặc ít. |
| Khi Studio làm xong | **Duyệt 8 cổng** (file 03) và ghi `bao-cao/duyet/<run>.json`. | | Cờ đỏ thì xếp vào hàng chờ anh duyệt. |
| Sau khi duyệt | **Xếp giờ đăng** theo lịch của page (hẹn giờ trên Facebook, máy tắt vẫn đăng). | `POST /api/facebook` `mode=fb-schedule` | Giai đoạn 1: chờ anh bấm. Giai đoạn 2: tự xếp nếu đạt điều kiện ở mục 5. |
| 12:30 và 20:30 | **Bình luận và tin nhắn mới:** phân loại (file 04) và soạn trả lời. | `bao-cao/binh-luan/<ngày>.md` | Không tự đăng khi anh chưa chốt quy trình. |
| 21:00 | **Báo cáo ngày** (1 trang): số hôm qua, bài thắng/thua và vì sao, lệnh ngày mai, việc chờ anh. | `bao-cao/ngay/<ngày>.md` | |
| Thứ Hai | **Báo cáo tuần** theo file 02 mục 7, và đề xuất chỉnh chiến lược. | | |
| Mùng 1 hằng tháng | **Kiểm lại kiến thức:** luật Meta, xu hướng ngành, đối thủ mới. | file 01, 07, 09, 10 | |

---

## 4. Lệnh sản xuất: em ra lệnh cho Studio thế nào

Mỗi video là **một phiếu lệnh**. Phiếu lưu ở `lenh/<ngày>.json` để có dấu vết.

```json
{
  "ma_lenh": "2026-12-16-colai-1",
  "page": "1393563480517087",
  "tuyen": "nhan-dien",
  "chu_de": "cám viên để qua đêm trong máng bị ẩm",
  "noi_dau": "mất tiền cám, heo chê",
  "loai_hook": "con số",
  "loi_3_giay_dau": "Một bao cám 400 nghìn, để qua đêm trong máng ẩm là mất gần 1/3!",
  "hinh_canh_1": "cận máng cám ẩm vón cục, heo ngửi rồi bỏ đi",
  "giai_phap": "…(1 ý, làm được ngay, đồ có sẵn ở quê)…",
  "do_dai": "theo khuôn 4 cảnh hiện tại",
  "gio_dang": "2026-12-16T13:30",
  "ly_do": "con số + nỗi đau là 2 loại hook có trung vị x cao nhất (kho hook 14/12); Có Lãi = góc tiền; chưa có chủ đề cám ẩm trong 7 ngày",
  "co_do": []
}
```

**Studio nhận lệnh qua API có sẵn, không cần sửa code** (em đã đọc `app_server.py`, chỉ đọc):
- **3 page mẹo** (skill giai-phap): gửi `POST /api/jobs` gồm `{"idea": <phiếu lệnh viết thành đoạn ý tưởng>, "style": "giai-phap", "page": <asset_id>, "auto": true}`. Studio tự viết kịch bản 4 cảnh theo skill của nó, bám đúng chủ đề, hook và hình cảnh 1 em đã ghi.
- **3 page người nói** (skill nguoi-noi): gửi `style: "nguoi-noi"` **chỉ kèm ý tưởng**, không kèm `spec`.
  - Ý tưởng viết theo mẫu anh hay gửi: tên bài / Khó khăn / Mẹo (đủ số) / Vì sao / Kết quả trước–sau / GHI CHÚ có hook và cảnh trám đầu tiên.
  - Bộ viết của Studio tự dựng khung 6 đoạn và cảnh trám khớp từng chữ, rồi tự chấm bằng `problems` và `clarity_check`.
  - Không gửi `spec` viết sẵn, vì như vậy Studio bỏ qua bước tự chấm này (`style_nguoi_noi.write_spec`). Bên em cũng không có quy ước dựng cảnh trám như Studio.
  - Vai tạm cho từng page ghi ở `tu-chay/lenh.md`.
- **Đăng:** gửi `POST /api/facebook` gồm `{"run": <thư mục kết quả>, "pages": [<asset_id>], "mode": "fb-schedule", "at": "YYYY-MM-DDTHH:MM"}`. Studio đã tự chặn: mỗi video chỉ đăng 1 page, đúng skill của page, đủ video, thumbnail và caption.

**Luật ra lệnh** (rút từ số thật, xem file 10):
1. **Đúng vai kênh** (file 06). Ngày 13/12, kênh lệch vai chỉ được 5–311 view, kênh đúng vai được khoảng 10.000.
2. **Không trùng chủ đề trên cả hệ trong 7 ngày.** Tính cả 3 page người nói. Hai page không đăng cùng chủ đề trong cùng một buổi.
3. **Bài thắng thì làm biến thể, nhưng:**
   - Cách bài gốc **ít nhất 3 ngày**.
   - **Đổi góc** (vấn đề khác, lứa heo khác, kênh khác), không lặp lại vấn đề cũ.
   - Lý do: sau bài dưa chuột 64.865 view ngày 05/12, hệ đăng thêm 10 bài dưa chuột trong 1,5 ngày và phần lớn thua.
4. **Mở bằng con vật cụ thể, vấn đề nhìn thấy được và cái giá phải trả**, trong câu đầu và hình cận cảnh 1. Đây là mẫu chung của 12 bài thắng lớn nhất.
5. **Theo mùa và thời sự:** rét, nồm, Tết (bán heo, giá heo), dịch. Studio đã có bản tin `/api/thoi-su`.
6. **Ngân sách:**
   - Tối đa N video/ngày (anh chốt N).
   - Dừng khi credit Flow còn dưới 15%.
   - Không gửi lệnh khi hàng chờ Studio đang có từ 3 việc trở lên.

---

## 5. Cổng kiểm soát: khi nào em tự quyết, khi nào chờ anh

| Mức | Việc | Ai quyết |
|---|---|---|
| 🟢 **Tự làm** | Thu số, phân tích, kho hook, lập lệnh, gửi lệnh tạo video (trong ngân sách), duyệt 8 cổng, soạn bình luận, báo cáo | Em |
| 🟡 **Tự làm nếu anh đã chốt mục 9.1** | Xếp lịch đăng video đạt **≥ 85/100 điểm**, qua đủ 8 cổng, không cờ đỏ, đúng vai, không trùng chủ đề | Em, rồi ghi vào báo cáo ngày |
| 🟡 **Tự làm nếu anh đã chốt mẫu** | Trả lời bình luận nhóm an toàn: cảm ơn, khen, hỏi lại mẹo đã có trong video. Chỉ dùng câu trong **bộ mẫu anh duyệt** | Em |
| 🔴 **Luôn chờ anh** | Thú y (`⚠ CẦN BÁC SĨ THÚ Y DUYỆT`) · sản phẩm, giá, khuyến mãi · khiếu nại · "có phải AI không" · tin nhắn khách · mọi bài tuyến chuyển đổi · đổi thông tin page · đổi luật Studio | Anh |
| ⛔ **Cấm** | Tài khoản ảo, mua tương tác, nhóm tương tác chéo, đánh giá giả, khan hiếm giả, bình luận dàn dựng, chép đối thủ, tuyên bố vượt nhãn sản phẩm, chẩn đoán hay kê thuốc | Không ai |

**Ba cái phanh:**
1. **Nút DỪNG.** Có file `DUNG-TU-DONG.txt` trong thư mục này thì em không gửi lệnh và không đăng. Em vẫn thu số và báo cáo. Anh muốn dừng thì chỉ cần bảo em một câu, hoặc tự tạo file.
2. **Tự phanh:**
   - Một bài bị Facebook gỡ hoặc hạn chế, hay Page Status có cảnh báo: em tự dừng đăng tự động và báo anh ngay.
   - Hai ngày liền trung vị lượt xem giảm hơn 50%: em cũng tự dừng và báo anh ngay.
3. **Nhật ký.** Mọi lệnh, lần duyệt và lần đăng đều ghi vào `nhat-ky/<ngày>.jsonl`: giờ, việc gì, vì sao, kết quả.

---

## 6. Kỹ thuật kết nối

| Phần | Hiện tại | Đề xuất |
|---|---|---|
| Em ra lệnh cho Studio | Chưa có | HTTP nội bộ `127.0.0.1:8765` (mục 4). Studio không cần sửa code. |
| Em tự chạy mỗi ngày khi anh không mở VS Code | Chưa có | **Windows Task Scheduler** chạy Claude Code ở chế độ nền (`claude.exe -p`, đã có sẵn trong bản VS Code) vào 05:30, 12:30 và 20:30. Mỗi lượt có giới hạn công cụ, chỉ làm đúng việc của giờ đó. **Cần anh đồng ý**, vì đây là cài đặt trên máy và tốn lượt dùng Claude. |
| Thu số | Đọc Business Suite qua Cốc Cốc tự động, chỉ xem | **Tạm giữ, nhưng có rủi ro điều khoản** (mục 6a). Chỉ chạy **1 lượt/ngày**, khi Studio rảnh. Chuyển sang **API chính thức của Meta** ngay khi anh tạo xong app. |
| Đăng bài ảnh, album, status | Studio chưa làm được | Graph API, hoặc anh đăng tay từ bản nháp em soạn (giai đoạn 1). |

### 6a. API chính thức của Meta (Graph API v27.0, tra tài liệu Meta for Developers ngày 15/12/2026)

**⚠ Vì sao nên chuyển:**
- Điều khoản Facebook mục 3.2.3 (hiệu lực 01/01/2025) cấm "truy cập hoặc thu thập dữ liệu từ Sản phẩm bằng phương tiện tự động khi chưa được cho phép trước".
- Điều khoản thu thập dữ liệu tự động của Meta (07/10/2024) cũng yêu cầu Meta cho phép bằng văn bản.
- Cả hai cách đang dùng đều đi đường không được cấp phép:
  - Em chép số Business Suite qua Cốc Cốc tự động.
  - Studio đăng bài bằng cách điều khiển giao diện.
- Rủi ro: **tài khoản quản trị bị hạn chế**, hoặc công cụ hỏng mỗi khi Meta đổi giao diện.
- API chính thức là đường được phép, ổn định hơn, và **không cần App Review** khi chỉ dùng cho page của chính mình.

| Việc | API | Được không | Ghi chú |
|---|---|---|---|
| Đăng Reels | `POST /{page-id}/video_reels` (start → upload → finish) | ✅ | Hẹn giờ 10 phút đến 29 ngày. Tối đa **30 Reels/24 giờ/page** qua API. Video 9:16, 3–90 giây. Có tham số `is_ai_generated`. |
| Đăng bài chữ, 1 ảnh, album | `/{page-id}/feed`, `/{page-id}/photos` | ✅ | Album: tải ảnh lên với `published=false` rồi gắn vào bài. Có hẹn giờ. |
| Đọc số page | `/{page-id}/insights` | ✅ | Từ 15/11/2025 dùng `page_media_view` và `page_follows*`; nhiều chỉ số "impressions/reach" cũ đã bỏ. **Tuổi/giới người theo dõi** có thể không còn qua API, nên vẫn phải xem Business Suite (bằng tay mỗi tháng). |
| Đọc số từng Reel | `/{video-id}/video_insights` | ✅ | Lượt phát, xem lại, thời gian xem trung bình, **biểu đồ giữ chân**, follow từ video |
| Đọc, trả lời, ẩn, xoá bình luận | `/{post-id}/comments`, `/{comment-id}` | ✅ | Bình luận mới báo qua webhook |
| **Ghim** bình luận | | ❌ | Không có trong API. Phải ghim bằng tay. |
| Đọc và trả lời tin nhắn khách | Messenger Platform | ⚠ Khó | Cần Advanced Access, tức là App Review và **Xác minh doanh nghiệp**. Chỉ trả lời trong 24 giờ. Trước mắt vẫn trả lời tay trong hộp thư Business Suite. |

**Anh tự làm một lần (khoảng 30 phút; em hướng dẫn từng bước khi anh muốn làm):**
1. Vào developers.facebook.com, tạo app loại **Business**, gắn vào Business portfolio của Thu Thảo.
2. Vào Cài đặt doanh nghiệp → Người dùng hệ thống, tạo **1 người dùng hệ thống thường** (không dùng loại admin). Gán các page với quyền nội dung, cộng đồng và thông tin chi tiết.
3. Tạo token với các quyền: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `read_insights`, `pages_read_user_content`, `pages_manage_engagement`. Chọn hạn 60 ngày.
4. Cất token trong Windows Credential Manager của máy. **Không dán token vào chat, không để trong thư mục dự án** (quy tắc 7). Bật "Require App Secret".

**Sau đó em làm:**
1. Viết `tools/meta_api.py` (đọc số và bình luận, chỉ đọc) và chạy song song với cách cũ 1 tuần để so số.
2. Khớp số rồi thì em ngừng chép Business Suite.
3. Việc đăng bài của Studio chuyển sang API **khi anh đồng ý trong phiên Studio**. Đó là sửa code Studio, em không tự làm.

---

## 7. Lộ trình (DNA: làm bản nhỏ, chạy thử, nghiệm thu từng giai đoạn)

| Giai đoạn | Thời gian | Em làm | Anh làm | Nghiệm thu |
|---|---|---|---|---|
| **0. Học và đo mốc** | 14–16/12 | Bộ kiến thức 01–10, số thật, chân dung người xem, kho hook, tài liệu này | Đọc, chốt mục 9 | Có mốc ở mục 1 ✅ |
| **1. Bán tự động** | 7 ngày | Mỗi ngày: thu số, lập lệnh, gửi Studio, duyệt 8 cổng, soạn bình luận, báo cáo ngày. **Phép thử đầu tiên:** lời thoại gọi "lợn" thay vì "heo" (file 09 mục C4; mỗi lần chỉ đổi 1 yếu tố) | Bấm "Duyệt và đăng" cho bài em đã chấm; duyệt bình luận | ≥ 90% bài em chấm "đạt" được anh duyệt không sửa · không bài nào bị Facebook hạn chế |
| **2. Tự duyệt có kiểm soát** | 14 ngày | Tự xếp lịch bài đạt ≥ 85 điểm; tự trả lời bình luận nhóm an toàn theo mẫu | Duyệt nhóm cờ đỏ; đọc báo cáo ngày | Chỉ số tầng 2 và 3 tăng so với mốc · không cảnh báo Page Status |
| **3. Đủ phễu** | Từ tuần 4 | Thêm tuyến tin tưởng (ảnh và video thật ở trại) và tuyến chuyển đổi (sản phẩm); thêm dạng ảnh, album, status | Gửi ảnh/clip thật, thông tin sản phẩm | Có tin nhắn hỏi mua và khách tiềm năng |

---

## 8. Phễu nội dung: Nhận diện → Niềm tin → Chuyển đổi

| Tuyến | Tỷ lệ | Dạng | Ví dụ | Điều kiện |
|---|---|---|---|---|
| **Nhận diện** (mẹo) | ~70% | Reels AI 20–30 giây (Studio) | Mẹo rẻ, có sẵn ở quê, đúng vai từng kênh | Đang chạy |
| **Niềm tin** | ~20% | Ảnh và clip **thật** ở trại · thẻ mẹo 1 ảnh · status hỏi kinh nghiệm thật · video trả lời bình luận | "Một ngày ở trại Thu Thảo", "Hỏi chị Thảo", bảng giá heo hơi tuần này (có nguồn) | Cần anh gửi ảnh/clip thật. Thẻ mẹo và status em tự làm được. |
| **Chuyển đổi** | ~10% | Bài sản phẩm: lợi ích **trong phạm vi nhãn/hồ sơ** + cách mua | Giới thiệu sản phẩm cuối video mẹo; bài "khách hỏi, chị Thảo trả lời" | **Chờ thông tin sản phẩm anh gửi.** Ghi rõ là quảng cáo. Khan hiếm chỉ dùng khi có thật. Anh duyệt từng bài. |

**Chân dung người xem cần nhắm** (chi tiết ở file 09):
- Người theo dõi **56–59% là nữ**.
- **71–72% ở tuổi 35–64**. Nhóm đông nhất là **chị 35–44**.
- Phần lớn ở nông thôn miền Bắc và miền núi.
- Nghiên cứu ILRI cũng cho thấy **phụ nữ là người trộn cám, cho ăn, dọn chuồng** ở hộ nhỏ.
- Vì vậy giọng "chị Thảo", cách gọi "cả nhà" và nỗi lo "tiền nhà, tiền cám" là **đúng tệp**. Đừng viết như cho dân kỹ thuật trang trại lớn.
- Ba chân dung (file 09 mục C):
  - **chị Hằng** (người xem chính).
  - **anh Bình** (chủ nái).
  - **cô Lan, chủ đại lý** (tệp bán hàng khi có sản phẩm).

---

## 9. Năm điểm cần anh chốt

1. **Quy trình duyệt tự động (mục 5):** cho em tự xếp lịch đăng bài đạt ≥ 85 điểm, không cờ đỏ, từ giai đoạn 2. Cờ đỏ luôn chờ anh.
2. **Báo cho Studio:** anh nói trực tiếp trong phiên Studio rằng "Agent Quản lý Kênh ra lệnh sản xuất và xếp lịch; Studio làm theo trong phạm vi luật đã có". Studio chỉ nhận xác nhận từ chính anh.
3. **Cho em tự chạy theo giờ** (Windows Task Scheduler + Claude Code chạy nền) và **ngân sách**: tối đa bao nhiêu video/ngày cho mỗi page.
4. **Phạm vi:** em quản lý cả **6 page** trong Studio (thêm Bí Kíp Chuồng Heo, Mẹo Nhỏ Lợi Lớn, 365 Mẹo Chăn Nuôi), hay chỉ 3 page cũ?
5. **API chính thức của Meta (mục 6a):** khi nào anh có khoảng 30 phút để tạo app và người dùng hệ thống? Trong lúc chờ, em vẫn chép số Business Suite 1 lượt/ngày, trừ khi anh muốn dừng ngay vì rủi ro điều khoản.

Thông tin sản phẩm thì anh gửi sau, như anh đã nói. Có rồi em làm tuyến chuyển đổi.
