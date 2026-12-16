# 01 · Facebook phân phối Reels thế nào và các luật làm mất lượt xem

Cập nhật: 15/12/2026 (thêm mục 6: luật công cụ tự động và Graph API). Meta đổi luật thường xuyên, nên **kiểm lại file này mỗi tháng**.

Độ tin cậy ghi ở từng mục:
- **Cao**: tài liệu chính thức của Meta, hoặc số liệu thật của kênh mình.
- **Trung bình**: nhiều nguồn thứ cấp nói giống nhau.
- **Thấp**: kinh nghiệm hoặc blog. Phải tự kiểm bằng số liệu kênh.

---

## 1. Kênh nhỏ sống nhờ "đề xuất"

- Reels chủ yếu được phát cho **người chưa theo dõi kênh**, qua mục đề xuất và gợi ý.
  - Ví dụ thật: video dưa chuột đạt 64.625 lượt xem khi Heo Khỏe Mỗi Ngày chỉ có khoảng 100–180 người theo dõi.
  - Nghĩa là gần như toàn bộ lượt xem đến từ đề xuất. **(Cao)**
- ⇒ **Page mất quyền được đề xuất thì mất gần hết lượt xem.**
  - Mọi luật ở mục 3 đều quan trọng vì chúng quyết định video và Page có được đề xuất hay không.
- Cách Facebook phát một video mới: **(Trung bình)**
  1. Thử với một nhóm người xem nhỏ.
  2. Tín hiệu tốt thì mở rộng thêm từng đợt.
  3. Vài giờ đầu cho tín hiệu sớm, nhưng video vẫn có thể bật lên sau vài ngày.
- Meta nói Reels **nguyên bản** được phân phối nhiều hơn hẳn. Video đăng lại hoặc chỉ sửa nhẹ thì bị giảm phân phối. **(Trung bình–Cao)**

## 2. Tín hiệu xếp hạng, xếp theo độ quan trọng với kênh mình

| Tín hiệu | Ý nghĩa | Đo bằng |
|---|---|---|
| Giữ chân 3 giây đầu | Người xem có dừng lại không | Lượt xem ≥3 giây ÷ lượt xem |
| Thời gian xem, tỷ lệ xem hết | Video có đáng xem đến cuối không | Thời gian xem trung bình ÷ độ dài video |
| **"Đúng sở thích thật"** (khảo sát UTIS, từ 01/2026) | Meta hỏi ngẫu nhiên người xem: "video này hợp sở thích bạn mức 1–5?" rồi dạy mô hình theo câu trả lời. Video được chấm hợp thì được đẩy, chấm không hợp thì bị hạ. Meta tự nói like, share và thời gian xem là tín hiệu "có nhiễu". **(Cao)** | Không đo trực tiếp được. Thể hiện qua lượt xem mở rộng và lượt theo dõi |
| Gửi, chia sẻ | Người xem gửi video cho người khác. Tín hiệu rất mạnh với mẹo hữu ích | Lượt chia sẻ |
| Bình luận thật có trả lời qua lại | Có thảo luận thật | Bình luận và lượt trả lời |
| Theo dõi sau khi xem | Người xem muốn xem tiếp kênh | Lượt theo dõi từ bài |
| Lưu | Mẹo đáng giữ lại | Lượt lưu |
| Tín hiệu xấu | Lướt qua nhanh, ẩn bài, bấm "không quan tâm", báo cáo | Thấy gián tiếp qua tỷ lệ giữ 3 giây thấp và lượt xem tụt |

**Hệ quả của khảo sát UTIS:** mồi tương tác không còn giúp được nhiều. Video phải làm **đúng người nuôi heo thấy hữu ích**. Câu kéo kiểu giấu đáp án làm người xem thấy bị lừa, nên dễ bị chấm điểm thấp.

---

## 3. Các luật làm GIẢM phân phối (áp vào kênh mình)

### 3.1 Nội dung AI không gắn nhãn – RỦI RO SỐ 1 (từ 02/12/2026) — Độ tin cậy: Cao

**Luật:**
- Video hoặc âm thanh **trông như thật mà do AI tạo** (người AI nói chuyện, giọng AI giống giọng thật) **bắt buộc gắn nhãn AI khi đăng**.
- Từ 02/12/2026, nếu Meta phát hiện bài như vậy mà không có nhãn:
  - Bài bị loại khỏi đề xuất. Người đã theo dõi vẫn thấy bài, bài không bị xoá.
  - Meta có thể gửi thông báo cho Page.
  - **Vi phạm lặp lại thì CẢ PAGE mất quyền được đề xuất.**
- Tự gắn nhãn thì **không** bị giảm phân phối. Bài bị nhận diện nhầm thì thêm nhãn hoặc yêu cầu xem xét lại.
- **Nhãn cho cả Page:** Page thường xuyên đăng **người do AI tạo** cần nhãn "**AI-generated Page**" (Trang do AI tạo). Nhãn này thay cho nhãn "AI creator" cũ.
  - Không gắn mà vẫn đăng thường xuyên → bị hạn chế tiếp cận.
  - Tự gắn → không bị giảm.
  - Độ tin cậy của phần nhãn Page: Trung bình–Cao. Cần kiểm tên nhãn tiếng Việt trên giao diện.

**Áp vào kênh mình:**
- **Mọi video** đều có chị Thảo do AI dựng và giọng AI, nên **100% bài thuộc diện bắt buộc gắn nhãn**.
- **Tên nhãn trên giao diện:** trang trợ giúp Facebook mới gọi là "AI content", tiếng Việt là "Nội dung AI". Bản cũ gọi là "AI info".
- Nút gắn nhãn là công tắc **"Thêm nhãn AI"** (Add AI label), nằm ở **màn hình chia sẻ hoặc đăng** của Reels. Có giao diện đặt nó trong "Cài đặt nâng cao". Vị trí chính xác trên Business Suite cần xác nhận bằng ảnh chụp màn hình. (Trung bình)
- Ngày 09/12 anh ghi lại là Business Suite chưa có công tắc này. Cần kiểm lại vì Meta đang đưa nút mới vào luồng đăng.
- Nếu Business Suite vẫn không có, đăng bằng trình soạn Reels của Facebook (bản web hoặc app), nơi có nút này.
- **Kiểm lại 15/12/2026:**
  - Nguồn: creators.facebook.com/blog/evolving-our-approach-to-labeling-ai-generated-content (02/12/2026). Luật trên vẫn đúng.
  - Graph API đăng Reels có tham số `is_ai_generated` (mục 6).
- **Quyết định của anh (14/12/2026):** Studio **không** thêm bước gắn nhãn AI.
  - Em giữ quyết định này và chỉ theo dõi rủi ro.
  - Dấu hiệu cần báo anh ngay: thông báo "nội dung cần nhãn AI", bài "không đủ điều kiện đề xuất", hoặc lượt xem từ người chưa theo dõi tụt hẳn. Hệ sống nhờ 99% lượt xem từ đề xuất.

### 3.2 Mồi tương tác (engagement bait) — Độ tin cậy: Cao

**Luật:**
- Chính sách có từ 12/2017 và vẫn còn trong Trung tâm minh bạch của Meta.
- Meta hạ bài, và **hạ cả Page nếu lặp lại nhiều lần**, với các kiểu sau:
  - Xin bình luận một chữ hoặc câu cố định, ví dụ "bình luận 'mẹo hay'".
  - Xin thả cảm xúc ("thả tim nếu…"). Xin bình chọn bằng cảm xúc cũng tính.
  - Xin chia sẻ ("chia sẻ ngay").
  - Xin tag bạn bè ("tag người cần biết").
- Luật áp cho cả **lời nói trong video**, không chỉ caption. Bình luận mồi tương tác cũng bị hạ.
- **Được phép:** hỏi ý kiến hoặc kinh nghiệm thật, xin lời khuyên. Ví dụ: "Nhà mình cho nái ăn mấy bữa?"

**Áp vào kênh mình:**
- Caption và câu CTA trong video gần như bài nào cũng có "bình luận 'mẹo hay', lưu lại, thả tim".
- Đây đúng là kiểu "lặp lại nhiều lần" có thể làm cả Page bị hạ.

### 3.3 Nội dung trùng lặp, không nguyên bản

- **Luật (Cao, Meta công bố 07/2025):** đăng lại cùng một video, hoặc video gần giống (cùng ý, cùng hình, cùng lời) nhiều lần thì bị giảm phân phối. Lặp lại nhiều có thể mất quyền kiếm tiền một thời gian.
- **Áp vào kênh mình (Trung bình, suy ra từ chính sách và số liệu kênh):**
  - Luật cũng đúng giữa các Page của mình với nhau.
  - Đăng cùng chủ đề, cùng mẫu lời, cùng mẫu caption và thumbnail lên 3–4 Page một lúc dễ bị coi là nội dung lặp hoặc sản xuất hàng loạt.
  - Nó còn làm mệt chính tệp người xem "nuôi heo" vốn đã nhỏ.

### 3.4 Tương tác giả, hành vi không xác thực — Độ tin cậy: Cao

- Thuộc Tiêu chuẩn cộng đồng, mục "Hành vi không xác thực". Các hành vi bị cấm:
  - Dùng tài khoản ảo (nick clone).
  - Mua like, mua follow, mua bình luận.
  - Vào nhóm "tương tác chéo".
  - Dùng nick cá nhân tự động bình luận.
- Hậu quả:
  - Meta tự ẩn bình luận nghi là giả và giảm phân phối bài.
  - Page có thể bị hạn chế và mất quyền kiếm tiền.
- ⇒ Agent **không làm** seeding kiểu này. Cách seeding sạch xem ở file 04.

### 3.5 Giật tít, giấu thông tin — Độ tin cậy: Trung bình

- Các câu như "thứ này", "đáp án trong video", "chưa chắc anh chị đã biết" xuất hiện ở bài nào cũng có.
  - Người xem thấy bị câu kéo, nên dễ chấm "không hợp sở thích" ở khảo sát UTIS và lướt qua nhanh.
  - Meta hạ các tiêu đề giấu hoặc thổi phồng thông tin. Rõ nhất là với bài có link.
- Gây tò mò thì được, nhưng phải **nêu đúng vấn đề cụ thể và hứa đúng kết quả** có trong video.

### 3.6 Nhạc có bản quyền — Độ tin cậy: Trung bình

- Dùng nhạc thương mại thì video có thể bị tắt tiếng, bị chặn hoặc bị giảm phân phối.
- Nên dùng thư viện nhạc của Meta (Sound Collection), hoặc nhạc tự tạo bằng `tools/tao_nhac.py` bên Studio Video.
- Bài "Windy Hill" lấy từ TikTok: **cần kiểm** xem Trạng thái tài khoản có thông báo bản quyền không.

### 3.7 Thú y, sức khoẻ vật nuôi

- Không chẩn đoán bệnh. Không nêu tên thuốc, liều, lịch tiêm hay phác đồ (theo DNA Thu Thảo).
- Nội dung về bệnh, đẻ khó, tiêm: đánh dấu **⚠ CẦN BÁC SĨ THÚ Y DUYỆT**.
- Các tuyên bố kiểu "20 năm không bệnh" hay "chữa được tiêu chảy" mà đối thủ hay dùng: **không học theo**.

---

## 4. Luật Việt Nam cần nhớ

- **Luật Quảng cáo sửa đổi số 75/2025/QH15**, hiệu lực từ 01/01/2026 **(Cao)**:
  - Người có ảnh hưởng (chị Thảo) quảng cáo trên mạng xã hội phải **cho người xem phân biệt rõ đó là quảng cáo**.
  - Quảng cáo sai sự thật gây thiệt hại thì bị phạt và phải bồi thường.
- Khi video nhắc tới sản phẩm của mình (cám, men…):
  - Ghi rõ đó là quảng cáo.
  - Chỉ nói đúng những gì nhãn và hồ sơ sản phẩm cho phép.

## 5. Kiểm tra "sức khoẻ" của Page ở đâu

- **Bảng điều khiển chuyên nghiệp → Trạng thái Trang / Trạng thái tài khoản** (tên mục có thể khác tuỳ giao diện).
  - Có chỉ báo **"Trạng thái đề xuất"** với các mức: đủ điều kiện · có thể đề xuất nhưng đang có rủi ro · bị tạm dừng đề xuất · không thể đề xuất.
  - Khi bị hạn chế, người đang theo dõi vẫn thấy bài, nhưng **mất đường tiếp cận người mới**. (Trung bình)
  - Xem vi phạm, bài "không đủ điều kiện đề xuất", cảnh báo bản quyền.
  - Kiểm **ngay buổi sáng** khi thấy lượt xem tụt bất thường.
- Thông báo của Page về "nội dung cần nhãn AI".

## 6. Luật về công cụ tự động (thêm 15/12/2026) — Độ tin cậy: Cao

- **Điều khoản Facebook mục 3.2.3** (hiệu lực 01/01/2025, facebook.com/terms.php): không được truy cập hoặc thu thập dữ liệu từ sản phẩm của Meta **bằng phương tiện tự động** nếu chưa được cho phép trước.
- **Điều khoản thu thập dữ liệu tự động** (07/10/2024, facebook.com/legal/automated_data_collection_terms): dùng bot hay scraper phải được Meta cho phép bằng văn bản.
- **Áp vào hệ mình:** `thu_thap_fb.py` (chép số Business Suite) và `dang_facebook.py` của Studio (điều khiển giao diện để đăng) đều **không phải đường được cấp phép**.
  - Giữ tần suất thấp (1 lượt/ngày), chỉ xem.
  - **Chuyển sang Graph API** (`CHIEN-LUOC-TU-DONG.md` mục 6a) ngay khi anh tạo xong app.
- **Developer Policies** (01/12/2026): cấm spam, cấm bot đăng với tần suất rất cao, cấm mua hoặc trao đổi lượt thích và chia sẻ.
- **Graph API cho Reels** có tham số `is_ai_generated` để khai báo video làm bằng AI. Anh đã chốt không thêm bước nhãn AI (14/12/2026); em chỉ ghi lại là API **có** cách làm, phòng khi anh đổi ý.
- **Không có API ghim bình luận.** Bình luận ghim luôn làm bằng tay.

---

## Nguồn

- [Meta Engineering – Adapting the Facebook Reels RecSys AI model based on user feedback (14/01/2026)](https://engineering.fb.com/2026/01/14/ml-applications/adapting-the-facebook-reels-recsys-ai-model-based-on-user-feedback/)
- [Meta Transparency – Repeatedly posting low-quality content (engagement bait, unoriginal)](https://transparency.meta.com/enforcement/taking-action/repeatedly-posting-low-quality-content/)
- [Meta Newsroom – Fighting Engagement Bait on Facebook (2017)](https://about.fb.com/news/2017/12/news-feed-fyi-fighting-engagement-bait-on-facebook/)
- [Meta Transparency – Inauthentic Behavior](https://transparency.meta.com/policies/community-standards/inauthentic-behavior)
- [Meta Transparency – Inauthentic sharing (content distribution guidelines)](https://transparency.meta.com/features/approach-to-ranking/content-distribution-guidelines/inauthentic-sharing)
- [TechCrunch – Meta crackdown on unoriginal Facebook content (14/07/2025)](https://techcrunch.com/2025/07/14/following-youtube-meta-announces-crackdown-on-unoriginal-facebook-content)
- [MediaNama – Meta to limit the reach of unlabelled AI content (12/2026)](https://www.medianama.com/2026/12/223-meta-limit-unlabelled-ai-content-instagram-facebook/)
- [Digital Today – repeat violations may trigger account-wide penalties](https://www.digitaltoday.co.kr/en/view/134512/meta-to-limit-recommendations-for-realistic-ai-content-without-labels-repeat-violations-may-trigger-account-wide-penalties)
- [Social Media Today – Facebook expands AI disclosures ("AI-generated Page")](https://socialmediatoday.com/news/facebook-expands-ai-disclosures/876232)
- [Meta Help – How to identify AI content on Meta products](https://www.meta.com/en-gb/help/artificial-intelligence/1783222608822690/)
- [Metricool – How to label AI-generated content on social media](https://metricool.com/how-to-label-ai-content/)
- [Heymark – Instagram and Facebook AI label: what changed and how to add it](https://heymark.ai/en/guides/meta-ai-label-photorealistic-images/)
- [Northwest Wine Report – primer on Facebook Page recommendation suspensions (02/2026)](https://www.northwestwinereport.com/2026/02/primer-on-facebook-page-recommendation-suspensions.html)
- [Facebook Creators – tips to earn on Content Monetization](https://creators.facebook.com/blog/new-tips-to-help-you-earn-on-facebook-content-monetization)
- [Thư viện pháp luật – Luật Quảng cáo sửa đổi 2025 số 75/2025/QH15](https://thuvienphapluat.vn/van-ban/Thuong-mai/Luat-Quang-cao-sua-doi-2025-so-75-2025-QH15-555035.aspx)
- [LuatVietnam – KOL quảng cáo cần lưu ý 4 quy định mới từ 01/01/2026](https://luatvietnam.vn/linh-vuc-khac/kols-quang-cao-san-pham-can-luu-y-04-quy-dinh-moi-tu-01-01-2026-883-106335-article.html)
