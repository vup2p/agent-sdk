---
name: chon-su-kien-theo-hook
description: Chọn và xếp mạch sự kiện dựa trên hook đã chọn trong <slug-nhan-vat>/hook/20-hook.md cùng dữ liệu raw và wiki; xuất Bảng thống kê sự kiện và Phân tích chọn sự kiện thành Markdown.
---

# Chọn sự kiện theo hook

Dùng khi đã có hồ sơ nhân vật theo cấu trúc `<slug-nhan-vat>/` gồm `hook/`, `raw/`, `wiki/` và người dùng đã chọn một hook trong bộ 20 hook (hoặc chỉ rõ sự kiện neo). Skill này thực hiện phần tương ứng **Bước 3B và 3C** của skill DANO MCN Tuyến nhân vật. Không viết kịch bản.

## Đầu vào

- Bắt buộc: slug nhân vật hoặc đường dẫn folder; số hook (1–20), câu hook đã chọn, hoặc mã/tên sự kiện neo trong hook.
- Dữ liệu: `<slug>/hook/20-hook.md`, mọi tệp Markdown liên quan trong `<slug>/wiki/` và `<slug>/raw/`.
- Có thể nhận thêm tuyến nhân vật (Tuyến 1 doanh nhân/KOC-KOL hoặc Tuyến 2 người nổi tiếng/truyền cảm hứng). Nếu không có, suy ra từ wiki và ghi giả định trong đầu ra.
- Nếu người dùng chưa nêu hook cụ thể, đọc file 20 hook và yêu cầu họ chọn. Nếu phiên chạy tự động không thể chờ phản hồi, dùng hook được đánh dấu đã chọn trong file; nếu không có, dừng và ghi rõ chưa thể xác định lựa chọn. Không tự chọn một hook tùy ý.

## Đầu ra

Tạo thư mục `<slug>/sukien/` nếu chưa có và ghi một tệp duy nhất:

- `Thong-ke-va-chon-su-kien.md` — gồm **hai phần riêng, theo đúng thứ tự liên tiếp**: `Bước 3B — Bảng thống kê sự kiện`, sau đó `Bước 3C — Phân tích chọn sự kiện`.

Nếu trong hồ sơ đã có quy ước thư mục output khác, dùng quy ước hiện hữu và ghi đường dẫn cuối cùng. Không ghi đè tệp đã có: lưu bản mới với hậu tố ngày `YYYY-MM-DD` hoặc số phiên bản. Tạo và lưu file bằng UTF-8.

## Quy trình

### 1. Đọc và lập danh mục hồ sơ

1. Đọc `hook/20-hook.md`, `wiki/index.md` (nếu có), toàn bộ bảng B–E trong wiki và các tệp raw liên quan. Đọc cả metadata YAML, ghi chú xác minh, mục mâu thuẫn và danh sách nguồn.
2. Tìm hook người dùng chọn theo số, nguyên văn, mã sự kiện neo (ví dụ `E7`) hoặc nội dung gần khớp. Xác nhận trong đầu ra câu hook, số hook và sự kiện neo. Nếu có nhiều cách hiểu, hỏi làm rõ trước khi chọn.
3. Lập danh sách mọi sự kiện được ghi trong Bảng B, C, D, E; gom các dòng nói về cùng một sự kiện nhưng vẫn giữ những ngày riêng nếu là diễn biến khác nhau. Bổ sung các mốc có trong raw/wiki mà chưa vào B–E nếu chúng có ý nghĩa cho mạch kể. Không coi đặc điểm, chiến lược hoặc triết lý đứng riêng là sự kiện.
4. Đối chiếu mỗi dữ kiện với raw tương ứng. Wiki là bản tổng hợp để định vị; raw là bằng chứng nền. Giữ mã nguồn, tên bài và ghi chú confidence như hồ sơ đã ghi. Không tự khẳng định đã xác minh độc lập, không suy đoán dữ kiện còn thiếu và không tra web trong skill này.
5. Với mâu thuẫn, giữ hai phương án kèm nguồn và đánh dấu cần kiểm tra. Nếu nguồn thiếu ngày chính xác, dùng cách ghi thời gian có trong hồ sơ (ví dụ “khoảng 2016”, “chưa rõ năm”).

### 2. Bước 3B — Bảng thống kê sự kiện (phần 1 của file)

Đưa **toàn bộ sự kiện ứng viên** từ B, C, D, E và raw/wiki liên quan vào bảng theo thứ tự thời gian. Không bỏ các sự kiện nhỏ, thất bại, tranh cãi, phản hồi, giải thưởng hay tin mới nhất chỉ vì không chọn vào kịch bản.

Mẫu bắt buộc:

| # | Thời điểm | Sự kiện (1 câu, có con số nếu có) | Vai trò trong hành trình | Độ nặng | ~giây nếu đưa vào | TikTok | Nguồn / ghi chú |
|---:|---|---|---|---|---:|---|---|

- **Vai trò:** `Xuất phát`, `Thử thách`, `Bước ngoặt`, `Tăng tốc`, `Hiện tại`; thêm `Hook` cho sự kiện neo. Có thể gán hai vai trò khi cần.
- **Độ nặng:** `⭐`, `Cao`, `TB`, `Thấp`. Chỉ dùng ⭐ cho sự kiện nổi bật nhất trong hành trình theo dữ liệu có nguồn; độ nổi bật không đồng nghĩa với độ tin cậy. Nếu hồ sơ chưa đủ căn cứ, không đánh ⭐.
- **~giây nếu đưa vào:** ước lượng thời lượng kể riêng mốc, gồm phần giải thích cần thiết; ghi số nguyên. Chỉ các sự kiện được đề xuất dùng/gộp cần ước lượng. Sự kiện bỏ ghi `—`.
- **TikTok:** để `chưa đánh giá` ở đầu, sau Bước 3C cập nhật thành `✓ dùng`, `✓ gộp`, hoặc `✗ chỉ để ảnh lướt`. Không thay thế một cuộc rà soát chính sách TikTok đầy đủ.
- **Nguồn / ghi chú:** mã nguồn và tên bài, trỏ tới raw/wiki nếu có; ghi rõ `chưa xác minh`, `một nguồn`, `nguồn tự công bố` hoặc bất kỳ cảnh báo nào đang có. Không làm mất liên kết Obsidian/đường dẫn tương đối.
- Sự kiện hook phải được nhận diện rõ, ví dụ `Hook · E7`; nếu sự kiện chưa khớp với Bảng E, ghi mã tạm `S01` và nêu đây là mã lập cho bảng này.
- Để một sự kiện có thể kể: đánh giá thời lượng nhất quán, thường 3–10 giây tùy độ phức tạp. Không dùng số giây như độ chính xác tuyệt đối.

Phía trên bảng ghi: nhân vật, tuyến (hoặc giả định), hook đã chọn, sự kiện neo, ngày lập. Phía dưới ghi chú những mâu thuẫn, mốc chưa xác minh, nguồn thiếu và sự kiện không thể xác định thời điểm. Nếu một bảng dài, vẫn giữ một bảng thống nhất.

### 3. Bước 3C — Phân tích chọn sự kiện (phần 2, nối tiếp 3B trong cùng file)

Chỉ bắt đầu phần này sau khi bảng 3B đã hoàn tất. Dùng mã sự kiện, thời điểm, độ nặng, nguồn và ghi chú đã có trong bảng; không lập bảng sự kiện thứ hai và không phân tích tách rời dữ liệu 3B. Viết các phần sau ngay bên dưới bảng 3B:

1. **Hook và câu hỏi cần khép:** trích hook đã chọn; diễn đạt câu hỏi mà kịch bản cần trả lời. Không viết lại hook theo hướng làm đổi ý.
2. **Mạch hành trình (1–2 câu):** nhân vật đi từ đâu, gặp trở ngại gì, rẽ ở đâu và tới đâu. Mạch phải trả lời được hook và bám dữ kiện.
3. **Sự kiện đề xuất cho kịch bản:** chọn các mốc thành một đường đi nhân quả/thời gian rõ. Bắt buộc có sự kiện neo của hook, ít nhất một thử thách/thất bại nếu hồ sơ có dữ liệu phù hợp, ít nhất một bước ngoặt là lựa chọn của nhân vật nếu có dữ liệu, và sự kiện mới nhất trong hồ sơ. Nếu hồ sơ không có một nhóm bắt buộc, ghi rõ “hồ sơ chưa có sự kiện đủ nguồn”, không bịa để lấp.
4. **Thời lượng:** liệt kê mã các mốc đã chọn và số giây dự kiến từng mốc; cộng thời lượng hook và kết. Mục tiêu tổng 90–110 giây. Nếu dữ liệu không đủ để đạt khung này, báo tổng khả thi và lý do; không kéo dài bằng lời chung chung. Gộp hoặc bỏ mốc ít đẩy mạch nhất khi vượt khung.
5. **Lý do bỏ/gộp:** ghi một dòng cho mỗi sự kiện `✗` hoặc `✓ gộp`, nêu lý do cụ thể. Những sự kiện này vẫn được giữ trong bảng 3B và có thể dùng làm tư liệu ảnh lướt.
6. **Phần dày nhất:** chỉ rõ một đoạn; Tuyến 1 là nước cờ chính và cơ chế/vì sao (chỉ nêu điều dữ liệu hỗ trợ), Tuyến 2 là thử thách và bước ngoặt. Nếu tuyến chưa rõ, áp dụng theo nội dung sự kiện và ghi giả định.
7. **Mâu thuẫn / giới hạn nguồn:** liệt kê ngắn các chi tiết đang ảnh hưởng đến lựa chọn, mức tin cậy và điều cần người dùng xác minh.
8. **Trạng thái duyệt:** kết thúc bằng câu: “Bạn duyệt các sự kiện sẽ vào kịch bản chưa? Muốn thêm, bỏ hay đổi phần dày nhất của bài không?”

Sau khi hoàn tất phân tích 3C, quay lại bảng 3B và cập nhật cột TikTok: `✓ dùng` cho mốc được kể; `✓ gộp` cho mốc được kết nhập vào câu/mốc khác; `✗ chỉ để ảnh lướt` cho mốc bị loại khỏi kịch bản. Đây là thao tác hoàn thiện bảng của bước trước dựa trên quyết định ở bước sau; không đổi thứ tự hai phần trong file. Lựa chọn này là lựa chọn biên tập; không gắn nhãn “vi phạm/không vi phạm” nếu không thực hiện bước kiểm tra TikTok riêng.

## Quy tắc biên tập và độ chính xác

- Viết bằng tiếng Việt, rõ và có thể kiểm tra lại. Dùng đúng danh xưng, tên tổ chức, ngày tháng và đơn vị như nguồn.
- Không bịa dữ kiện, trích dẫn, động cơ, quan hệ nhân quả, kết quả sau sự kiện hoặc mức độ nổi tiếng. Phân biệt dữ kiện nguồn với phân tích biên tập.
- Với tranh cãi, chỉ ghi sự kiện công khai và phản hồi đã có nguồn; không lặp lại tin đồn hoặc tự suy ra ai đúng.
- Giữ nguyên cảnh báo “được cho là”, “nguồn thuật lại”, “chưa xác minh” khi nguồn dùng cách diễn đạt dè dặt.
- Ưu tiên nối sự kiện bằng hệ quả hoặc lựa chọn có căn cứ, không biến bảng thành danh sách thành tích rời rạc.
- Không viết kịch bản, caption, tiêu đề hoặc nội dung ảnh lướt trong skill này.
- Không sửa dữ liệu gốc trong `raw/`, `wiki/` hay `hook/`; chỉ tạo tệp output đã nêu ở trên.

## Mẫu cấu trúc file đầu ra

```markdown
---
type: event-selection
step: 3B
status: draft
person: <tên nhân vật>
selected_hook: <số hoặc mã>
created: <YYYY-MM-DD>
---

# Thống kê và chọn sự kiện — <Tên nhân vật>

**Hook đã chọn:** …  
**Sự kiện neo:** …  
**Tuyến:** …

## Bước 3B — Bảng thống kê sự kiện

<bảng thống kê đầy đủ>

## Bước 3C — Phân tích chọn sự kiện

<phân tích dựa trên bảng 3B ở ngay phía trên>
```

## Hoàn tất

Sau khi tạo file, phản hồi ngắn gọn với đường dẫn markdown có thể bấm tới file, hook/sự kiện neo đã dùng, và nêu rõ nếu có mâu thuẫn hoặc dữ kiện thiếu ảnh hưởng tới lựa chọn. Không hỏi duyệt nếu chưa ghi xong file; câu hỏi duyệt đã nằm ở cuối phần 3C.
