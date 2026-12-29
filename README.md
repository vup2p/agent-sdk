# Prompt Agent API

API Python nhận prompt tự do và dùng Claude Agent SDK để chạy agent. Model được gọi qua SayGM. Request không có `session_id` tạo phiên mới; các lượt trả lời dùng cùng `session_id` để tiếp tục phiên đang chờ.

## 1. Nhìn cấu trúc

```text
app/main.py                         FastAPI và lời gọi Claude Agent SDK
workspace/.claude/skills/           skills được nạp từ workspace
workspace/Xuân Bắc/raw/             dữ liệu đầu vào mẫu
workspace/Xuân Bắc/wiki/            kết quả skill sẽ tạo
workspace/                          nơi lưu file agent tạo qua các request
compose.yaml                       cấu hình chạy bằng Docker
```

`GET /skills` liệt kê các skill có trong workspace (thông tin tùy chọn). `POST /runs` gửi prompt trực tiếp cho SDK, không yêu cầu chọn skill. Agent có thể đọc và sửa file trong workspace, tìm kiếm web bằng `WebSearch` và đọc URL bằng `WebFetch`. Toàn bộ `/workspace` trong container được lưu vào thư mục `workspace/` trên máy host, gồm skills, dữ liệu và file agent tạo.

## 2. Cấu hình SayGM

File `.env` cần có `SAYGM_API_KEY` và tùy chọn `SAYGM_ROUTING=default`. `SAYGM_API_URL` hiện tại trỏ vào `/v1/chat/completions`; Claude Agent SDK cần giao thức Anthropic Messages, nên Compose dùng `https://api.saygm.com` làm base URL. Có thể đặt `CLAUDE_MODEL=claude-sonnet-5-5` trong `.env`. `MODEL_NAME_CHECK` hiện tại không được dùng vì model phải hỗ trợ Anthropic Messages và là model Claude.

Log Docker ghi lại lúc bắt đầu request, skill, model cấu hình, session đang chờ và trạng thái kết thúc, số lượt chạy, chi phí và usage do SDK cung cấp. Log ứng dụng dùng múi giờ Asia/Ho_Chi_Minh, ngày DD/MM/YYYY. Prompt và câu trả lời không được ghi vào log.

## 3. Chạy

```bash
docker compose up --build -d
curl http://127.0.0.1:8020/health
curl http://127.0.0.1:8020/skills
```

Trang tài liệu API: <http://127.0.0.1:8020/docs>.

Nếu cổng 8020 đã có ứng dụng khác dùng, đổi `API_PORT` trong `.env` rồi chạy lại Compose.

Thử prompt tự do:

```bash
curl -X POST http://127.0.0.1:8020/runs \
  -H 'Content-Type: application/json' \
  -d '{"prompt":"Tóm tắt ngắn gọn thông tin về Xuân Bắc từ tài liệu có sẵn."}'
```

Phản hồi giữ `answer` và `session_id`, bổ sung `status`, `questions`, `question_id` và `error`. Client cần kiểm tra `status` trước khi hiển thị kết quả cuối.

Chọn skill và prompt riêng trong JSON body; tên skill là tên thư mục trong `workspace/.claude/skills/`:

```bash
curl -X POST http://127.0.0.1:8020/runs \
  -H 'Content-Type: application/json' \
  -d '{"skill":"cao-data-nhan-vat","prompt":"Tìm và thu thập nguồn về Nguyễn Văn A."}'
```

Skill `cao-data-nhan-vat` cần API truy cập được `192.168.15.201` qua cổng 8091 (search) và 8010 (fetch). Nếu không kết nối được, API trả `503` kèm cổng lỗi.

## 4. Thêm skill

Tạo `workspace/.claude/skills/<tên-skill>/SKILL.md` với YAML frontmatter `name` và `description`; skill sẽ được nạp trực tiếp từ workspace. Nếu skill dùng tài liệu bổ sung, đặt chúng trong cùng folder. Đặt dữ liệu bổ sung cần agent xử lý ở nơi phù hợp bên trong `workspace/`.



## 5. Hỏi đáp nhiều lượt với AskUserQuestion

Ví dụ dùng skill `chon-su-kien-theo-hook` (thay folder bằng hồ sơ thực tế):

```http
POST /runs
Content-Type: application/json

{"skill":"chon-su-kien-theo-hook","prompt":"Chọn sự kiện cho hồ sơ Xuân Bắc, tôi chưa chọn hook."}
```

Khi agent gọi `AskUserQuestion`, HTTP 200 trả về (nội dung câu hỏi và ID thực tế do agent/SDK tạo):

```json
{
  "answer": "",
  "session_id": "<session-uuid>",
  "status": "waiting_for_answer",
  "question_id": "<tool-use-id>",
  "questions": [{
    "question": "Bạn muốn chọn hook nào?",
    "header": "Hook",
    "options": [
      {"label":"Hook 1","description":"Mô tả hook thứ nhất"},
      {"label":"Hook 2","description":"Mô tả hook thứ hai"}
    ],
    "multiSelect": false
  }],
  "error": null
}
```

Client hiển thị nguyên `questions`, giữ `session_id` và `question_id`, rồi gửi:

```http
POST /runs
Content-Type: application/json

{
  "session_id": "<session-uuid>",
  "question_id": "<tool-use-id>",
  "answers": {"Bạn muốn chọn hook nào?":"Hook 2"}
}
```

Key trong `answers` phải khớp chính xác **tất cả** nội dung `question` của lượt chờ. Value là chuỗi: nhãn lựa chọn hoặc câu trả lời tự do; nhiều lựa chọn được nối bằng `, `. Nếu lượt chỉ có một câu hỏi, có thể dùng `prompt` thay `answers`. Không gửi cả hai, không gửi lại `skill` hoặc header `X-Skill`. `question_id` bắt buộc khi trả lời để ngăn câu trả lời cũ áp vào câu hỏi mới.

Nếu cần hỏi tiếp, response vẫn là `waiting_for_answer`, cùng `session_id` nhưng `question_id` mới. Lặp lại cho tới:

```json
{
  "answer": "Đã tạo hồ sơ/sukien/Thong-ke-va-chon-su-kien.md ...",
  "session_id": "<session-uuid>",
  "status": "completed",
  "questions": [],
  "question_id": null,
  "error": null
}
```

Trạng thái:

| status | Ý nghĩa / hành động client |
|---|---|
| `running` | Agent đang chạy; poll `GET /runs/{session_id}` |
| `waiting_for_answer` | Hiển thị câu hỏi, gửi câu trả lời; chưa hoàn tất |
| `completed` | Kết quả cuối thành công nằm trong `answer` |
| `failed` | Kết thúc do lỗi/timeout; đọc `error`, không coi là thành công |

POST chờ tối đa khoảng 25 giây trước khi trả trạng thái hiện tại, nên request dài có thể nhận `running`. GET trả snapshot ngay; client có thể poll mỗi 1–2 giây. Sau khi POST trả lời đã được chấp nhận, nếu mất kết nối hãy GET trạng thái trước khi thử gửi lại. POST tạo phiên mới chưa có idempotency key: mất response đầu tiên có thể khiến client không biết ID; gửi lại sẽ tạo phiên mới.

Lỗi validation trả HTTP 422; không tìm thấy/hết thời gian lưu phiên trả 404; câu trả lời trùng, sai `question_id`, hoặc phiên không chờ trả 409; quá nhiều phiên đang hoạt động trả 503. Lỗi SDK/provider được lưu dưới `status=failed` (HTTP 200) để client vẫn có ID tra cứu; đây là thay đổi so với HTTP 502 trước đây. `GET /health`, `GET /skills`, prompt tạo phiên mới và `X-Skill` khi tạo phiên vẫn tương thích.

### Cách SDK tiếp tục phiên và giới hạn vận hành

Đã cố định `claude-agent-sdk==0.2.205`. Theo [tài liệu user input](https://code.claude.com/docs/en/agent-sdk/user-input), `AskUserQuestion` đi qua `can_use_tool`; callback trả `PermissionResultAllow(updated_input={...input, "answers": ...})`. API dùng `ClaudeSDKClient` với stream hai chiều và hook `PreToolUse`; tool hỏi có trong `tools` nhưng không đưa vào `allowed_tools` để tránh bỏ qua callback. Các tool khác giữ allowlist cũ; callback không tự cấp quyền cho tool ngoài danh sách.

API cấp UUID qua `ClaudeAgentOptions.session_id`, kiểm tra ID trong init/result, lưu registry trong bộ nhớ và giữ connection SDK ở một background task riêng. Khi client trả lời, API mở đúng callback đang chờ trên connection đó: không gửi lại prompt, không khởi tạo agent mới, không giả lập câu trả lời bằng văn bản hội thoại.

SDK cũng hỗ trợ `ClaudeAgentOptions(resume=...)` để mở lại transcript của một phiên đã dừng ([tài liệu session](https://code.claude.com/docs/en/agent-sdk/sessions)). Workflow này sử dụng tiếp tục phiên **đang sống**, không dùng `resume` để thay thế kết quả tool đang chờ và chưa hỗ trợ khôi phục callback sau restart.

Chạy **một Uvicorn worker, một replica** như Dockerfile hiện tại. Restart/rebuild API làm mất registry và phiên chờ; ID cũ trả 404, không âm thầm tạo phiên khác. Phiên kết thúc được lưu trong bộ nhớ tối đa một giờ (dọn khi truy cập API). Mặc định tối đa 32 phiên hoạt động; chờ mỗi câu trả lời tối đa 1800 giây và tổng một phiên tối đa 3600 giây, gồm cả thời gian chờ. Có thể cấu hình environment trong container: `AGENT_MAX_SESSIONS`, `AGENT_ANSWER_TIMEOUT`, `AGENT_RUN_TIMEOUT`. Timeout kết thúc với `failed`. API hiện chưa có xác thực/phân quyền phiên; chỉ triển khai trong mạng tin cậy hoặc sau gateway có xác thực.

SayGM nhận giao thức Anthropic Messages theo cấu hình Compose. `AskUserQuestion` và điều phối phiên do Claude Code/SDK xử lý tại container; provider vẫn phải trả được tool calls hợp lệ. Không thể suy ra provider hỗ trợ chỉ từ tên tool có trong cấu hình.

## 6. Kiểm tra bằng Docker

```bash
docker compose up --build -d
docker build --target test -t claude-agent-sdk-test .
docker run --rm claude-agent-sdk-test
```

Tests dùng SDK giả lập qua HTTP ASGI để kiểm tra hai lượt hỏi liên tiếp, chỉ một kết nối/prompt SDK, giữ ID, tách biệt phiên, gửi trùng đồng thời, validation, lỗi provider và timeout. Đây không thay thế kiểm tra provider thật.

Kiểm tra provider thật (cần cấu hình SayGM hợp lệ; có phát sinh token):

```bash
docker compose exec -T api python < tests/integration_workflow.py
```

Kết quả kiểm tra ngày 29/12/2026 (Asia/Ho_Chi_Minh): provider SayGM với model cấu hình `claude-sonnet-5-6` đã trả hai lời gọi `AskUserQuestion` liên tiếp; API nhận câu trả lời Alpha rồi Red, giữ nguyên session ID qua cả ba response và trả `completed` với nội dung chứa cả hai lựa chọn. Không suy rộng kết quả này cho mọi model hoặc provider khác.

Bản container cuối cùng đã pass 7 test tự động và kiểm tra provider thật hai lượt nói trên. Smoke test với `skill=chon-su-kien-theo-hook` cũng đã trả câu hỏi về hồ sơ còn thiếu, nhận câu trả lời yêu cầu hủy và kết thúc `completed` với cùng session ID. Smoke test này xác nhận tương tác của skill; chưa kiểm tra chất lượng tài liệu thống kê sự kiện đầu ra. `GET /health` trả `{"status":"ok"}` sau rebuild.
