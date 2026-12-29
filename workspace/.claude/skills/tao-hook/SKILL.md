---
name: tao-hook
description: Tạo 20 câu hook theo 20 công thức từ hồ sơ nhân vật trong <slug-nhan-vat>/raw và <slug-nhan-vat>/wiki; chọn Top 3 và lưu Markdown vào <slug-nhan-vat>/hook. Chỉ dùng khi cần tạo hoặc sửa bộ hook cho một nhân vật.
---

# Tạo hook nhân vật

Tạo 20 câu mở đầu cho nội dung kể chuyện về một nhân vật. Áp dụng cho **Tuyến 1 – doanh nhân / KOC-KOL** và **Tuyến 2 – người nổi tiếng / truyền cảm hứng**. Chỉ tạo hook; không viết kịch bản hoặc nội dung ảnh lướt.

## Đầu vào và đầu ra

- Đầu vào: thư mục `<slug-nhan-vat>/raw/` và `<slug-nhan-vat>/wiki/` trong workspace. Người dùng có thể đưa đường dẫn đến thư mục nhân vật hoặc slug. Nếu chưa chỉ rõ mà workspace chỉ có một thư mục nhân vật phù hợp, dùng thư mục đó; nếu có nhiều thư mục, hỏi chọn nhân vật.
- Đọc toàn bộ file liên quan trong `wiki/`, đặc biệt: `index.md` để xác định tên và tuyến; Bảng A để lấy danh tính; Bảng B/D để kiểm mốc, con số và dấu ấn; Bảng C để xác định câu chuyện/nước cờ/bước ngoặt mà hook dẫn vào; Bảng E để chọn **sự kiện neo**. Đối chiếu `raw/` và mục “Mâu thuẫn & cần kiểm tra” trước khi dùng dữ kiện. Tên file có thể khác mẫu; nhận diện theo nội dung.
- Chỉ dùng dữ kiện có trong `raw/` và `wiki/`. Không biến nhận định, chiến lược hoặc chi tiết chưa xác minh thành một sự kiện có thật. Giữ mã nguồn và cảnh báo độ tin cậy hiện có; nếu dữ kiện chỉ có một nguồn yếu, ghi rõ ở phần cần kiểm tra, không gọi là đã xác minh độc lập.
- Đầu ra: tạo thư mục `<slug-nhan-vat>/hook/` nếu chưa có, rồi lưu kết quả vào `<slug-nhan-vat>/hook/20-hook.md`. File gồm bảng 20 hook, Top 3 khuyên dùng, nguồn/các điểm cần kiểm tra liên quan, và câu hỏi chọn hook. Báo đường dẫn file cho người dùng và hỏi chọn hook. Không tự chọn hook trừ phiên chạy tự động không có người trả lời.

## Chuẩn của một hook tốt

Hook là **cửa vào câu chuyện**, không phải một câu slogan đứng riêng.

**Quy tắc bắt buộc: mỗi hook phải gắn liền với MỘT sự kiện nổi bật trong Bảng E.** Người xem phải nhận ra ngay “chuyện gì đã xảy ra, khi nào”: một quyết định, một thương vụ, một khoảnh khắc viral, một con số kỷ lục, một biến cố, một lần bị nghi ngờ. Hook chỉ nói về một chiến lược, một nguyên lý kinh doanh hay một cấu trúc chi phí mà không có sự kiện cụ thể → **loại, viết lại**.

Mỗi hook phải có đủ 4 thành phần:

1. **Danh tính rõ**: tên nhân vật hoặc danh xưng nhận ra ngay. Riêng hook kiểu Đối xứng thời gian / Bị hoài nghi của tuyến 2 được giấu tên ở câu đầu (dùng “cô”, “anh”) vì tên sẽ lộ ở câu series ngay sau.
2. **Sự kiện neo**: sự kiện cụ thể lấy từ Bảng E, có mốc thời gian (năm, tuổi, giai đoạn, “giữa mùa COVID”, “trên sóng Shark Tank”…) hoặc khoảnh khắc nhận diện được.
3. **Con số/chi tiết đắt** đi kèm sự kiện đó.
4. **Vòng mở** mà kịch bản sẽ trả lời: “đã làm cách gì”, “vì sao”, “điều gì đã xảy ra”, “từ đâu mà đi được tới đây”.

**Độ dài:** khoảng 20–40 chữ, có thể gồm 2–3 câu. Câu 1 đặt sự kiện và mâu thuẫn/tương phản (đọc trong 3–5 giây đầu); câu sau nối thẳng vào thân bài. **Không viết hook cộc lốc dưới 15 chữ** kiểu slogan.

**Ví dụ hook:**
- *Tuyến 1 – Tương phản + câu hỏi cách làm:* “Từ cậu sinh viên trốn học đến ông trùm thống trị ngành F&B Hà Nội. Tuấn Tự Do đã làm cách gì để nhân bản chuỗi quán nhậu lên tới 18 cơ sở tại Hà Nội?”
- *Tuyến 1 – Cảnh hiện tại + lật về quá khứ:* “Ngày hôm nay, những em nhỏ từng được Mái ấm gia đình Việt giúp đỡ có thể đứng trước ông Lê Phước Vũ và nói lời cảm ơn. Nhưng nhiều năm về trước, khi bắt đầu sự nghiệp, chính ông cũng chẳng có gì nhiều để cho đi.”
- *Tuyến 2 – Đối xứng thời gian:* “20 tuổi một mình sang Thái Lan với khao khát sống đúng với giới tính của mình. 15 năm sau cũng tại Thái Lan, cô xuất sắc đạt vị trí á hậu quốc tế, trở thành cái tên có sức ảnh hưởng nhất nhì showbiz Việt.”
- *Tuyến 2 – Bị hoài nghi:* “Có 1 thời, người ta tin rằng anh chỉ là một hiện tượng nhất thời. Một cái tên nổi lên quá nhanh, quá khác biệt và cũng nhận về không ít nghi ngờ. Nhưng 14 năm sau, anh đã trở thành hiện tượng âm nhạc được mọi người yêu mến và đón nhận.”

**Ví dụ hook kém → sửa:**
- “Bằng Harvard, nghề chính: bán vé xem phim và bỏng ngô.” → quá ngắn, không tên, không sự kiện. Sửa: “Cầm bằng MBA Harvard, Minh Beta không ở lại Mỹ mà về Thái Nguyên mở rạp phim vé 50.000 đồng. Quyết định tưởng ngược đời ấy đã tạo ra chuỗi rạp được định giá 1.000 tỷ như thế nào?” (sự kiện neo: về nước mở rạp đầu tiên năm 2014)
- “Thuê mặt bằng rẻ hơn đối thủ 10 lần mà vẫn thuộc nhóm vận hành tốt nhất. Bài toán chi phí ấy được giải thế nào?” → chỉ là chiến lược, không có sự kiện. Sửa: “Năm 2020, rạp phim cả nước đóng cửa vì COVID, vậy mà chuỗi rạp vé rẻ của Minh Beta vẫn chốt được 8 triệu USD từ quỹ Nhật. Anh đã làm gì để nhà đầu tư tin?” (sự kiện neo: gọi vốn Daiwa giữa mùa dịch)

## 20 công thức hook

| # | Công thức | Mô tả | Ví dụ gốc | Hợp tuyến |
|---|---|---|---|---|
| 1 | Câu hỏi sốc | câu hỏi buộc người xem dừng lại | “Tại sao người nghèo lại tiêu nhiều tiền hơn người giàu?” | cả hai |
| 2 | Nghịch lý | điều trái lẽ thường | “Càng ít khách quán càng lãi to.” | cả hai |
| 3 | Tuyên bố ngược | quan điểm/quyết định đi ngược số đông | “Content hay không khiến khách mua hàng.” | 1 |
| 4 | Điều ít ai biết | lật mặt ít người biết phía sau thành công | “Điều ít ai biết về chủ tịch…” | cả hai |
| 5 | Kết treo | không đưa hết thông tin | “Nhưng đó chưa phải là điều khiến tất cả choáng váng nhất…” | cả hai |
| 6 | Twist | bất ngờ phút cuối | “Hóa ra người khách quen ấy lại là… kiểm tra viên giấu mặt!” | cả hai |
| 7 | Từ… đến… (vượt khó) | xuất phát thấp → thành tựu cao | “Từ bảo vệ thành ông chủ chuỗi nhà máy cơ khí.” | cả hai |
| 8 | Đối xứng thời gian | “X tuổi… / Y năm sau…” cùng một nơi, một việc | “20 tuổi một mình sang Thái Lan… 15 năm sau cũng tại Thái Lan…” | 2 |
| 9 | Cảnh hiện tại → lật về quá khứ | mở bằng khoảnh khắc hôm nay rồi quay về lúc chưa có gì | “Ngày hôm nay… Nhưng nhiều năm về trước…” | cả hai |
| 10 | Bị hoài nghi / định kiến | người đời từng không tin → nay chứng minh | “Có 1 thời, người ta tin rằng anh chỉ là một hiện tượng nhất thời…” | 2 |
| 11 | Thất bại / biến cố | kể lần vấp ngã để tạo đồng cảm | “Ba năm sau, cửa hàng đứng trước nguy cơ phá sản…” | cả hai |
| 12 | Gia đình / người thân | hy sinh, lời dặn, hoàn cảnh gia đình (chỉ khi có chi tiết thật) | “Mẹ tôi từng nhịn ăn để tôi đóng học phí.” | 2 |
| 13 | Cảm động | khoảnh khắc xúc động có thật | “Những em nhỏ từng được giúp đỡ đứng trước ông và nói lời cảm ơn.” | 2 |
| 14 | Con số gây sốc / thành tựu | con số lớn nhất, kỷ lục | “Video này có 1,2 triệu lượt xem chỉ sau 48h.” | 1 |
| 15 | Danh sách | “3 quyết định / 3 nước đi…” | “3 nước đi đưa … lên đỉnh.” | 1 |
| 16 | Nước cờ / bí quyết | một quyết định kinh doanh cụ thể và kết quả | “Cách tạo fanpage 0 đồng vẫn ra đơn đều.” | 1 |
| 17 | So sánh nhanh | với đối thủ, với thị trường, trước – sau | “Mở quán cà phê hay bán trà sữa? Cái nào lời hơn?” | 1 |
| 18 | Sự kiện thời sự đang diễn ra | tin mới nhất về nhân vật | “Ngay lúc này: …” | cả hai |
| 19 | Người nổi tiếng khác gắn với nhân vật | collab, cố vấn, đối tác, người từng nhận xét (có nguồn) | “Lý do Sơn Tùng không cần chạy quảng cáo.” | cả hai |
| 20 | Bối cảnh thời đại / lịch sử | đặt nhân vật vào một giai đoạn lớn | “Giữa lúc nước Nga chìm trong hỗn loạn, anh bán mì gói ở xứ người…” | cả hai |

**Áp dụng an toàn cho người thật** (bắt buộc):
- *Điều ít ai biết, Bị hoài nghi, Thất bại / biến cố*: chỉ dùng sự kiện đã được báo chí đưa tin; tranh cãi thì chỉ nêu sự kiện và phản hồi đã công khai. Không cáo buộc, không ám chỉ sai phạm, không nhắc lại nội dung tin đồn.
- *Gia đình, Cảm động*: chỉ dùng nếu có chi tiết thật có nguồn; không bịa chuyện.
- *Người nổi tiếng khác gắn với nhân vật*: chỉ trích câu nói có nguồn; không có thì viết dạng sự kiện (“kết hợp cùng Snoop Dogg…”, “Forbes xếp ông vào…”).
- *Con số gây sốc*: dùng số liệu thật về nhân vật/công ty.

## Cách trình bày và chọn Top 3

Viết **20 hook, mỗi công thức 1 câu**. Bảng: `# | Công thức | Câu hook | Sự kiện neo (Bảng E) | Kịch bản sẽ trả lời` — cột “Sự kiện neo” ghi số thứ tự + tên ngắn sự kiện; cột cuối ghi ngắn (≤ 10 chữ) câu chuyện/nước cờ/bước ngoặt trong Bảng C mà hook dẫn vào. Hook không ghi được “Sự kiện neo” thì viết lại. Hook không trùng sự kiện neo quá 4 lần; mỗi sự kiện ⭐ có ít nhất 2 hook.

Công thức không hợp tuyến (cột “Hợp tuyến”) vẫn viết, nhưng ưu tiên dồn sự kiện ⭐ vào các công thức hợp tuyến.

Chỉ dùng sự thật có trong hồ sơ đầu vào. Không bịa trích dẫn, không gán lời cho nhân vật.
Nếu một công thức đòi chi tiết mà hồ sơ không có (nhất là Gia đình / người thân, Cảm động, Bị hoài nghi), không tự tạo tình tiết để lấp chỗ trống. Ghi rõ công thức thiếu dữ kiện trong file để người dùng bổ sung nguồn; chỉ hoàn tất câu hook đó khi có dữ kiện phù hợp.

**Lọc vi phạm TikTok cho hook:** rà nhanh 20 hook trước khi lưu. Hook có nội dung có thể bị gỡ như kích động bạo lực/thù ghét, quấy rối, xâm phạm đời tư, nội dung tình dục liên quan trẻ em hoặc lừa đảo → 🔴, viết lại. Hook giật tít gây hiểu lầm, tuyên bố làm giàu nhanh, danh xưng tuyệt đối không nguồn, chê đích danh đối thủ hoặc khuyến khích dùng hàng hóa bị quản lý → 🟠, viết lại hoặc đánh dấu ⚠ kèm lý do ngắn ở cột cuối. Hook có ⚠ không được vào Top 3. Đây là đánh giá rủi ro theo ngữ cảnh, không phải phán quyết của TikTok.

Sau bảng 20 hook, chọn **Top 3 khuyên dùng**, mỗi hook 1 dòng lý do và nói rõ kịch bản sẽ xoay quanh nước cờ / bước ngoặt nào:
- **Tuyến 1:** ưu tiên hook gắn sự kiện ⭐, sự kiện gần nhất, hook tương phản và hook mở ra một nước cờ phân tích được.
- **Tuyến 2:** ưu tiên công thức Đối xứng thời gian, Bị hoài nghi, Từ… đến…, Cảnh hiện tại → lật về quá khứ, Thất bại / biến cố, Điều ít ai biết, Gia đình, Cảm động.

Cuối file ghi nguồn/cảnh báo chỉ liên quan đến các hook đã dùng, rồi đặt đúng một câu hỏi:

> Bạn chọn hook nào để mình triển khai kịch bản? Bạn có thể gửi số thứ tự, sửa lại câu hook theo ý bạn, hoặc ghép 2 hook với nhau.

**Dừng ở đây.** Không viết kịch bản hay nội dung ảnh lướt trong lượt này. Nếu người dùng xin thêm hook theo một góc, đọc lại dữ kiện cho góc đó, viết thêm hook theo cùng chuẩn rồi hỏi lại. Ngoại lệ: phiên chạy tự động không có người trả lời thì dùng hook số 1 trong Top 3 và ghi rõ đã tự chọn.
