<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="Một slide trong bộ slide mẫu: biểu đồ đường so nhân sự cửa hàng với kế hoạch, bên cạnh biểu đồ cột theo vị trí" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md) | [Español](./README.es.md) | [Português](./README.pt-BR.md) | **Tiếng Việt**

**Từ báo cáo và số liệu thành bộ slide kể chuyện bằng dữ liệu, vẫn sửa được.**

Bảy skill cho AI agent (Claude Code, Codex, Antigravity, ZCode) theo cách làm *storytelling with data* (SWD). Agent dừng bốn lần để bạn duyệt. Kết quả là file PowerPoint có **biểu đồ gốc, sửa được dữ liệu**. Mọi con số trên biểu đồ đều được đối chiếu với file của bạn.

Đây là bản tiếng Việt rút gọn. Nội dung đầy đủ nằm ở [bản tiếng Anh](./README.md).

## Chỉ cần gửi một tin nhắn

Bạn không cần biết kỹ thuật hay gõ lệnh. Hãy chép tin nhắn dưới đây, điền vào các chỗ trong ngoặc vuông rồi gửi cho AI agent của bạn:

```text
Hãy cài bộ skill Data Story Slide Deck từ https://github.com/trongtrd/data-story-slide-deck theo hướng dẫn trong README.
Sau đó dùng skill deck-orchestrator để làm bài trình bày từ báo cáo [đường dẫn tới báo cáo] và các bảng kết quả trong [đường dẫn tới thư mục].
Người nghe là [ai]. Mục đích là [họ cần quyết định hoặc hiểu điều gì].
Thiếu thông tin gì thì hỏi tôi, và chờ tôi duyệt ở từng bước.
```

**Báo cáo của bạn đã chốt?** Nếu kết luận không được thay đổi, hãy thêm câu này:

```text
Kết luận của báo cáo đã chốt. Hãy giữ nguyên kết luận và con số, và hỏi tôi trước khi sửa bất cứ điều gì.
```

### Bạn cần có

- Một AI agent mở được file và chạy được lệnh trên máy của bạn. Trang chat không truy cập được file thì chưa đủ.
- Báo cáo (Word, PDF hoặc văn bản) và các bảng số liệu của báo cáo (CSV hoặc Excel). Biểu đồ được vẽ từ các bảng này.
- Python 3.10 trở lên. Nếu máy chưa có, agent sẽ báo cho bạn.

### Điều gì diễn ra tiếp theo

1. Agent cài bộ skill và đọc file của bạn. Agent có thể xin phép bạn trước.
2. Agent hỏi vài câu về người nghe và mục đích, câu nào cũng có đáp án gợi ý.
3. Agent dừng bốn lần để bạn xem: bối cảnh, mạch chuyện, biểu đồ và bộ slide đã dựng. Bạn trả lời “Duyệt”, hoặc nói chỗ cần sửa theo cách của mình.
4. Bạn nhận file PowerPoint `output/presentation.pptx`. Bấm vào biểu đồ bất kỳ để sửa số liệu.

## Skill nào dùng khi nào

**Không chắc thì dùng `deck-orchestrator`.** Skill này xem bộ slide đang ở bước nào rồi lần lượt gọi các skill khác. Bạn chỉ cần gọi tên skill khác khi muốn quay lại một bước cụ thể. Mỗi bước đều cần các bước trước đã được duyệt.

| Skill | Vai trò | Dùng khi | Tin nhắn mẫu |
|---|---|---|---|
| `deck-orchestrator` | Điều phối cả quy trình | Bắt đầu làm, hoặc làm tiếp bộ slide dở dang | Dùng deck-orchestrator làm tiếp bộ slide trong [thư mục] và cho tôi biết đang ở bước nào. |
| `deck-context-griller` | Bước 1: người nghe, mục đích, thông điệp chính | Người nghe, mục đích hoặc thông điệp chính thay đổi | Dùng deck-context-griller. Người nghe giờ là ban giám đốc, hãy cập nhật bối cảnh. |
| `deck-storyline-builder` | Bước 2: thứ tự và tiêu đề các slide | Cần sửa mạch chuyện, thứ tự hoặc tiêu đề | Dùng deck-storyline-builder. Đưa kết luận lên đầu và rút còn 8 slide. |
| `deck-visual-planner` | Bước 3: biểu đồ cho từng slide | Biểu đồ khó đọc hoặc không khớp thông điệp | Dùng deck-visual-planner. Slide 4 khó hiểu, cho tôi xem phương án biểu đồ khác. |
| `deck-builder` | Dựng file PowerPoint | Đã duyệt biểu đồ, hoặc cần sửa một slide | Dùng deck-builder. Tôi đã duyệt kế hoạch biểu đồ, hãy dựng file PowerPoint. |
| `deck-reviewer` | Bước 4: soát slide với số liệu của bạn | Sắp trình bày hoặc gửi bộ slide | Dùng deck-reviewer. Soát bộ slide và liệt kê các câu người nghe có thể hỏi. |
| `deck-finisher` | Chỉ chỉnh bố cục | Nội dung đã ổn nhưng bố cục chưa đẹp, trước khi bạn duyệt lần cuối | Dùng deck-finisher. Chỉnh ngắt dòng và chiều cao biểu đồ, giữ nguyên chữ và số. |

## Tự cài đặt

Cần Python 3.10 trở lên. PowerPoint hoặc LibreOffice là tùy chọn, dùng để xuất ảnh kiểm tra.

| Agent | Cách cài |
|---|---|
| **Claude Code** | `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace` rồi `claude plugin install data-story-slide-deck@data-story-slide-deck` |
| **Codex** | `codex plugin marketplace add trongtrd/data-story-slide-deck` rồi `codex plugin add data-story-slide-deck@data-story-slide-deck` |
| **Antigravity** | Clone repo rồi chạy `python 40_plugin/install.py` |
| **ZCode** | Clone repo rồi chạy `python 40_plugin/install.py --target zcode` |

Cài xong, hãy gửi tin nhắn ở trên và bỏ câu đầu tiên.

## Ngôn ngữ của slide

Quy tắc tiêu đề và chữ hiện có cho tiếng Anh và tiếng Việt. Với tiếng Việt, tiêu đề dài khoảng 8–16 âm tiết và không tách từ ghép khi xuống dòng.

Thư viện slide mẫu, phần đánh giá, câu hỏi thường gặp và danh sách những gì đã hoặc chưa kiểm thử nằm ở [bản tiếng Anh](./README.md).

## Giấy phép

Code theo Apache-2.0, nội dung theo CC BY 4.0. Dự án dựa trên cách làm của **storytelling with data** nhưng không liên kết và không được tổ chức này bảo trợ. Chi tiết ở [`NOTICE`](./NOTICE).
