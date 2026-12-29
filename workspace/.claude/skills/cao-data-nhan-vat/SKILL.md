---
name: cao-data-nhan-vat
description: Thu thập và lưu hồ sơ nguồn web về một cá nhân cụ thể, mỗi URL thành một Markdown trong thư mục raw của nhân vật; dùng khi cần nghiên cứu nguồn sâu và đánh giá độ xác thực.
metadata:
  short-description: Cào và lưu nguồn dữ liệu nhân vật
---

# Cào dữ liệu cho một nhân vật

## Mục tiêu

Với đầu vào là **một cá nhân cụ thể**, tìm và đọc sâu các nguồn web về người đó. Mỗi URL đã fetch được lưu thành một file Markdown riêng trong `raw/` của nhân vật, kèm thông tin nguồn, nội dung đã lấy và đánh giá độ xác thực. Thu thập đa chiều, không dừng ở tiểu sử.

## Đầu vào và thư mục

- Đầu vào tối thiểu: tên cá nhân. Nếu có, dùng thêm tên khác/biệt danh, nghề nghiệp, tổ chức liên quan, địa bàn, link người dùng đưa để phân biệt người trùng tên.
- Nếu tên chưa đủ phân biệt, tìm kiếm thăm dò rồi dựa vào nghề/tổ chức/ngữ cảnh để xác định đúng người. Hỏi người dùng chỉ khi còn nhiều người phù hợp và việc chọn nhầm sẽ làm sai hồ sơ.
- Tạo một thư mục cho mỗi cá nhân: `<slug-nhan-vat>/raw/`. Dùng slug ổn định, chữ thường, không dấu, nối từ bằng `-`. Không ghi đè một người khác do trùng tên; thêm định danh nghề/tổ chức khi cần.
- Không tạo dữ kiện suy đoán thành sự thật. Tách rõ dữ kiện được nguồn nói, nhận định của nguồn và đánh giá của người thu thập.

## Quy trình

### 1. Lập bộ truy vấn

Tạo các truy vấn tiếng Việt, bổ sung tiếng Anh hoặc ngôn ngữ khác nếu nhân vật hoạt động quốc tế. Mỗi chủ đề cần ít nhất một lượt search riêng; thay phiên dùng tên đầy đủ, tên gọi khác, tên tổ chức/sản phẩm và biến thể không dấu. Truy vấn nên cụ thể, có thể thêm năm, địa điểm, tên sự kiện hoặc từ khóa `phỏng vấn`, `báo cáo`, `phản hồi`, `hồ sơ`.

Bao phủ những nhóm phù hợp với nhân vật:

- Nhận diện và xuất thân: nghề nghiệp, học vấn nếu có nguồn, quê quán, khởi đầu sự nghiệp; tránh để nhóm này lấn át phần còn lại.
- Mốc sự nghiệp theo thời gian, tác phẩm/sản phẩm/dự án, thành tích và giải thưởng.
- Bước ngoặt, thất bại, giai đoạn bị nghi ngờ, quyết định hoặc chiến lược đáng chú ý.
- Số liệu, tài sản/doanh nghiệp, thương vụ, gọi vốn, M&A hoặc quy mô hoạt động; ghi rõ kỳ đo và đơn vị.
- Phát ngôn, phỏng vấn, quan điểm; tìm bản gốc hoặc nguồn trích dẫn đầy đủ.
- Khủng hoảng, tranh cãi, cáo buộc và phản hồi của các bên; không trình bày cáo buộc như sự thật đã xác nhận.
- Hoạt động xã hội/cộng đồng, đời sống công chúng có liên quan trực tiếp tới mục tiêu nghiên cứu.
- Sự kiện, nội dung lan truyền/viral và hoạt động mới nhất.
- Nguồn sơ cấp: website/tài khoản chính chủ, thông cáo, hồ sơ doanh nghiệp/cơ quan, video hoặc bài phỏng vấn gốc.

Chọn tuyến chủ đề theo nghề chính: với doanh nhân/KOC/KOL, đào sâu kinh doanh, con số, thương vụ, chiến lược và khủng hoảng; với nghệ sĩ/người nổi tiếng/người truyền cảm hứng, đào sâu tác phẩm, thành tích theo năm, lần đầu được biết đến, bước ngoặt, khó khăn, hoạt động cộng đồng và tin mới nhất. Nếu nhân vật ít được báo chí đưa tin, mở rộng alias, podcast/phỏng vấn, trang ngành và mạng xã hội; đánh dấu rõ nội dung tự công bố hoặc phân tích.

### 2. Search lấy URL

Dùng search endpoint nội bộ đã cấu hình. Mỗi truy vấn gọi riêng, giới hạn 20 kết quả, ngôn ngữ/địa bàn mặc định là `vi`/`VN` khi phù hợp:

```sh
curl -X POST 'http://192.168.15.201:8091/v1/search' \
  -H 'Content-Type: application/json' \
  -d '{"q":"tên nhân vật + chủ đề cụ thể","limit":10,"language":"vi","country":"VN"}'
```

Đọc kết quả, lấy URL thật từ response, tiêu đề và snippet nếu có. Search lại với truy vấn khác khi kết quả chỉ lặp tiểu sử, không có nguồn sơ cấp, thiếu mốc quan trọng, hoặc đưa ra một sự kiện/con số mới cần truy nguyên. Từ nguồn đã tìm được, dùng tên người/tổ chức/sự kiện/con số mới làm truy vấn tiếp theo để đào sâu và đối chiếu.

Chuẩn hóa URL vừa đủ để loại fragment và tham số tracking; giữ lại tham số cần để trang hoạt động. Trong mỗi file raw, ghi URL đúng một lần ở trường `url`; bỏ trường `canonical_url` nếu trùng với `url`, chỉ giữ trường này khi URL chuẩn thực sự khác URL đã fetch. Khi lưu nội dung fetch, xóa dòng `URL Source:` nếu nó lặp URL đã có trong frontmatter. Loại URL trùng sau chuẩn hóa. Theo dõi cả URL và tên miền gốc: mặc định chỉ lấy tối đa 2 bài từ cùng một tên miền cho mỗi chủ đề/sự kiện, và không để một tên miền chiếm quá khoảng 1/3 tổng số nguồn đã chọn nếu còn nguồn độc lập phù hợp. Chỉ vượt mức này khi bài bổ sung bằng chứng hoặc góc nhìn riêng; ghi lý do. Không lấy nhiều bài đăng lại cùng thông cáo hoặc cùng một nội dung chỉ để tăng số URL. Không coi snippet search là nội dung đã xác minh; chỉ dùng nó để quyết định trang nào cần fetch.

Trước khi fetch, rà soát danh sách theo ba lớp: URL trùng sau chuẩn hóa, cùng bài được đăng lại ở URL khác, và nhiều bài cùng tên miền lặp lại một sự kiện/dữ kiện. Giữ URL gốc hoặc bản có nội dung đầy đủ nhất; với bản đăng lại chỉ giữ nếu nó có thông tin, phản hồi hoặc bằng chứng riêng đáng kể. Ưu tiên đa dạng tên miền và nguồn sơ cấp/độc lập hơn số lượng kết quả.

### 3. Fetch từng URL

Fetch từng URL bằng endpoint nội bộ:

```sh
curl --get 'http://192.168.15.201:8010/' --data-urlencode 'url=https://example.com/bai-viet'
```

Fetch toàn bộ nội dung endpoint trả về có thể đọc được. Nếu lỗi, thử lại một lần sau khi bỏ fragment `#:~:text=`. Nếu vẫn lỗi, tìm URL đăng lại hoặc nguồn gốc khác bằng search. Không giả vờ đã đọc trang nếu chỉ có snippet, paywall, trang đăng nhập hoặc lỗi. Ghi kết quả lỗi vào file Markdown nếu URL có ích cho hồ sơ, kèm trạng thái và lý do; nếu không có nội dung để lưu, vẫn tạo file nguồn với ghi chú fetch thất bại.

### 4. Lưu một file Markdown cho mỗi URL

Lưu trong `<slug-nhan-vat>/raw/`. Tên file nên gồm mã nguồn tăng ổn định và slug ngắn từ tiêu đề, ví dụ `N001-ten-bai-viet.md`. Mỗi URL đã chọn chỉ có một file. Không tạo file riêng cho URL trùng hoặc bản đăng lại không có giá trị bổ sung; ghi các URL đó và lý do loại trong ghi chú lượt thu thập nếu cần kiểm toán. Nếu hai URL cùng nội dung nhưng mỗi URL có giá trị cần lưu riêng, giữ cả hai và ghi quan hệ trùng/lặp.

Dùng mẫu sau:

```markdown
---
source_id: N001
url: "https://example.com/bai-viet"
title: "Tiêu đề bài"
publisher: "Tên nguồn"
author: "Tác giả nếu có"
published_at: "YYYY-MM-DD hoặc chưa rõ"
fetched_at: "YYYY-MM-DD"
status: ok | partial | blocked | fetch_error
source_type: bao_chinh_thong | bao_nganh | nguon_chinh_chu | ho_so_co_quan | mang_xa_hoi | podcast_video | tong_hop | khac
confidence: cao | trung_binh | tu_cong_bo | mot_nguon | thap | chua_danh_gia
confidence_reason: "Lý do ngắn, dựa trên tính độc lập, uy tín, bằng chứng và đối chiếu"
person_match: "xac_nhan | kha_nang | khong_chac"
---

# Tiêu đề

## Lý do lưu / chủ đề
...

## Nội dung đã fetch
Nội dung trang đã làm sạch, giữ nguyên ý và các chi tiết cần đối chiếu. Có thể rút gọn phần lặp/quảng cáo; không viết lại thành dữ kiện mới.

## Dữ kiện đáng chú ý
- [N001] ... (ngày/mốc; ghi rõ đây là lời nguồn tự công bố nếu vậy)

## Ghi chú xác thực
- Bằng chứng hoặc cách bài viết hỗ trợ thông tin:
- Nguồn độc lập đối chiếu / mâu thuẫn:
- Hạn chế, thiên lệch hoặc phần chưa xác minh:
```

Nếu fetch lỗi, giữ frontmatter có `status` thích hợp, điền URL/tiêu đề/nhà xuất bản nếu biết, và thay phần nội dung bằng mô tả lỗi cùng cách đã thử. `fetched_at` là ngày thực hiện fetch; ngày xuất bản không được suy ra từ ngày crawl.

### 5. Đánh giá độ xác thực

Đánh giá ở cấp nguồn, không biến điểm số thành khẳng định chắc chắn:

- **cao**: nguồn sơ cấp có hồ sơ/tài liệu trực tiếp hoặc nguồn báo chí đáng tin, bài có tác giả/ngày/bằng chứng rõ; thông tin trọng yếu được nguồn độc lập xác nhận.
- **trung_binh**: nguồn báo/ngành có thể quy trách nhiệm nhưng bằng chứng hạn chế, hoặc một phần thông tin đã được đối chiếu.
- **tu_cong_bo**: người/tổ chức tự nói về mình; hữu ích làm đầu mối nhưng không phải xác nhận độc lập.
- **mot_nguon**: chỉ tìm thấy một nguồn có thể quy trách nhiệm, chưa đối chiếu độc lập.
- **thap**: trang tổng hợp/giải trí không rõ biên tập, nội dung vô danh, diễn giải thiếu nguồn, hoặc nguồn có dấu hiệu sai lệch.
- **chua_danh_gia**: chưa đủ nội dung để chấm, thường do fetch lỗi/bị chặn.

Độ uy tín của tên miền không tự động làm mọi câu trong bài thành đúng. Với tranh cãi, cáo buộc, số liệu kinh doanh, mốc gây tranh luận và dữ kiện định dùng làm kết luận, tìm nguồn độc lập hoặc nguồn sơ cấp; ghi rõ bất đồng và phần chưa xác minh. Phân biệt nguồn độc lập với các bài đăng lại cùng một thông cáo.

## Hoàn tất lượt thu thập

Tiếp tục search/fetch cho tới khi các nhóm phù hợp đã được phủ và các truy vấn mới chủ yếu lặp lại nguồn/dữ kiện đã có. Trước khi kết thúc, đếm số URL và số tên miền duy nhất; rà lại các bài cùng tên miền và cùng sự kiện để bỏ bản lặp không có giá trị riêng. Trong phản hồi hoàn tất, nêu đường dẫn thư mục nhân vật, số URL đã lưu, số tên miền duy nhất, số nguồn fetch lỗi/bị chặn và những khoảng trống lớn cần xác minh. Không tạo bản tổng hợp ngoài `raw/` trừ khi người dùng yêu cầu.
