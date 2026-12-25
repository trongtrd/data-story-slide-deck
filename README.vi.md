<p align="center">
  <img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_03.png" alt="Một slide trong bộ slide mẫu: biểu đồ đường so sánh số nhân sự tại cửa hàng với kế hoạch, bên cạnh là biểu đồ cột theo vị trí công việc" width="90%">
</p>

# Data Story Slide Deck

[English](./README.md) | [简体中文](./README.zh-CN.md) | [日本語](./README.ja.md) | [한국어](./README.ko.md) | [Español](./README.es.md) | [Português](./README.pt-BR.md) | **Tiếng Việt**

**Làm slide từ báo cáo và số liệu, có mạch chuyện và chỉnh sửa được trong PowerPoint.**

[![CI](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml/badge.svg)](https://github.com/trongtrd/data-story-slide-deck/actions/workflows/ci.yml) [![Release](https://img.shields.io/github/v/release/trongtrd/data-story-slide-deck?label=release)](https://github.com/trongtrd/data-story-slide-deck/releases) [![License](https://img.shields.io/badge/license-Apache--2.0%20%2B%20CC%20BY%204.0-blue)](#giấy-phép-và-nguồn-tham-khảo)

Data Story Slide Deck là bộ bảy skill (gói hướng dẫn để AI agent làm theo) dành cho Claude Code, Codex, Antigravity và ZCode, áp dụng phương pháp *storytelling with data* (SWD). Quy trình có bốn bước duyệt để bạn kiểm soát nội dung. Bạn nhận được một file PowerPoint với **biểu đồ sửa được số liệu trực tiếp**, kèm một bản HTML để xem bằng trình duyệt. Mọi con số trên biểu đồ đều được đối chiếu với dữ liệu nguồn.

> [!NOTE]
> **Phiên bản `v0.2.1`** sửa bốn lỗi gặp phải khi làm slide từ một báo cáo thật: trên bản HTML, cột không còn che nhãn số; biểu đồ giữ nguyên kích thước sau mỗi lần bấm; màu và chữ đậm được kiểm tra trước khi bạn duyệt biểu đồ, không phải sau đó; khi bỏ qua cả một mục của báo cáo, agent cho bạn biết có bao nhiêu câu bị lược theo. Bản `v0.2.0` trước đó có ba điểm mới: chuyển một báo cáo đã hoàn thiện thành slide mà vẫn giữ nguyên kết luận; cho xem trước mọi biểu đồ dự kiến rồi mới duyệt; kiểm tra kỹ hơn tiêu đề, câu chữ và việc slide có nói chắc hơn số liệu cho phép hay không. Những gì đã được kiểm thử có trong mục [Status and limitations](./40_plugin/README.md#status-and-limitations) (tiếng Anh).

[Bắt đầu](#bắt-đầu-bằng-một-tin-nhắn) · [Chọn skill](#chọn-skill-phù-hợp) · [Tự cài đặt](#tự-cài-đặt) · [Vì sao có dự án này](#vì-sao-có-dự-án-này) · [Slide mẫu](#slide-mẫu) · [Cách hoạt động](#cách-hoạt-động) · [Có hợp với bạn không?](#có-hợp-với-bạn-không) · [Hỏi đáp](#hỏi-đáp)

---

## Bắt đầu bằng một tin nhắn

Bạn không cần rành kỹ thuật, cũng không phải gõ lệnh nào. Chép tin nhắn dưới đây, điền vào chỗ trong ngoặc vuông rồi gửi cho AI agent:

```text
Hãy cài bộ skill Data Story Slide Deck từ https://github.com/trongtrd/data-story-slide-deck theo hướng dẫn trong README.
Sau đó dùng skill deck-orchestrator để làm bài trình bày từ báo cáo [đường dẫn tới báo cáo] và các bảng kết quả trong [đường dẫn tới thư mục].
Người nghe là [ai]. Mục đích là [họ cần quyết định hoặc hiểu điều gì].
Thiếu thông tin gì thì hỏi tôi, và chờ tôi duyệt ở từng bước.
```

**Báo cáo đã chốt, không được thay đổi kết luận?** Thêm câu này vào tin nhắn:

```text
Kết luận của báo cáo đã chốt. Hãy giữ nguyên kết luận và con số, và hỏi tôi trước khi sửa bất cứ điều gì.
```

### Cần chuẩn bị gì

- **Một AI agent mở được file và chạy được lệnh trên máy của bạn,** chẳng hạn Claude Code, Codex, Antigravity hoặc ZCode. Các trang chat trên web không mở được file trong máy nên không dùng được.
- **Báo cáo** (Word, PDF hoặc văn bản thuần) **và các bảng số liệu đi kèm** (CSV hoặc Excel). Biểu đồ được vẽ từ những bảng này, nên slide chỉ có những con số đã có trong file của bạn.
- **Python 3.10 trở lên.** Nếu máy chưa có, agent sẽ báo cho bạn.

### Các bước sau khi gửi

1. Agent cài bộ skill và đọc file của bạn, có thể sẽ xin quyền trước.
2. Bạn trả lời vài câu hỏi về người nghe và mục đích. Câu nào cũng có sẵn gợi ý.
3. Bạn duyệt lần lượt bối cảnh, mạch chuyện, biểu đồ và bộ slide đã dựng. Nếu đồng ý, trả lời “Duyệt”; nếu chưa, cho agent biết cần sửa gì.
4. Bạn nhận file PowerPoint `output/presentation.pptx`. Muốn sửa số liệu, bấm chuột phải vào biểu đồ rồi chọn **Edit Data**.

Hướng dẫn chi tiết dành cho AI agent nằm trong [README tiếng Anh](./README.md#start-with-one-message), phần “For AI agents”.

---

## Chọn skill phù hợp

**Nếu chưa biết chọn skill nào, cứ dùng `deck-orchestrator`.** Skill này xác định bộ slide đang ở bước nào rồi gọi các skill còn lại theo thứ tự. Chỉ khi muốn quay lại một bước cụ thể, bạn mới cần gọi tên skill khác. Bước trước phải được duyệt thì mới làm được bước sau.

| Skill | Nhiệm vụ | Dùng khi | Tin nhắn mẫu |
|---|---|---|---|
| `deck-orchestrator` | Điều hành quy trình từ đầu đến cuối | Bắt đầu một bộ slide mới hoặc làm tiếp bộ còn dang dở | “Dùng deck-orchestrator làm tiếp bộ slide trong [thư mục] và cho tôi biết đang ở bước nào.” |
| `deck-context-griller` | Bước 1: làm rõ người nghe, mục đích và thông điệp chính | Một trong ba điều này thay đổi | “Dùng deck-context-griller. Người nghe giờ là hội đồng quản trị, hãy cập nhật bối cảnh.” |
| `deck-storyline-builder` | Bước 2: sắp xếp thứ tự và đặt tiêu đề slide | Mạch chuyện, thứ tự hoặc tiêu đề chưa ổn | “Dùng deck-storyline-builder. Đưa kết luận lên đầu và rút còn 8 slide.” |
| `deck-visual-planner` | Bước 3: chọn biểu đồ cho từng slide | Biểu đồ khó đọc hoặc không làm rõ thông điệp | “Dùng deck-visual-planner. Slide 4 khó đọc, cho tôi xem vài phương án biểu đồ khác.” |
| `deck-builder` | Dựng file PowerPoint | Đã duyệt biểu đồ, hoặc có slide cần sửa | “Dùng deck-builder. Tôi đã duyệt phương án biểu đồ, hãy dựng file PowerPoint.” |
| `deck-reviewer` | Bước 4: đối chiếu slide với số liệu của bạn | Sắp trình bày hoặc gửi bộ slide đi | “Dùng deck-reviewer. Kiểm tra bộ slide và liệt kê những câu người nghe có thể hỏi.” |
| `deck-finisher` | Chỉnh bố cục, giữ nguyên nội dung | Nội dung đã ổn nhưng bố cục chưa đẹp, và bạn chưa duyệt lần cuối | “Dùng deck-finisher. Chỉnh lại chỗ xuống dòng và chiều cao biểu đồ, giữ nguyên chữ và số.” |

---

## Tự cài đặt

Máy cần có Python 3.10 trở lên. Nếu có thêm Microsoft PowerPoint hoặc LibreOffice, bộ công cụ sẽ xuất được slide thành ảnh để kiểm tra; không có cũng không sao. Các tùy chọn khác được trình bày trong [`40_plugin/README.md`](./40_plugin/README.md) (tiếng Anh).

### Chạy thử không cần agent (khoảng một phút)

```bash
git clone https://github.com/trongtrd/data-story-slide-deck.git
cd data-story-slide-deck
python 40_plugin/install.py --deps-only                  # tạo môi trường Python riêng trong ~/.data-story-slide-deck
python 40_plugin/scripts/deckctl.py smoke --keep ./demo  # dựng ví dụ hai slide có sẵn
```

Kết quả gồm file `demo/output/presentation.pptx` và một bản HTML. Mở file PowerPoint, bấm chuột phải vào biểu đồ và chọn **Edit Data** là sửa được số liệu. Nếu máy có PowerPoint hoặc LibreOffice, thư mục `demo/renders/` có thêm ảnh chụp từ chính file `.pptx` đó. Ví dụ này dùng số liệu giả định và bỏ qua các bước duyệt; bộ slide của bạn thì phải qua đủ bốn bước.

### Cài vào agent bạn đang dùng

| Agent | Cách cài |
|---|---|
| **Claude Code** | Chạy `claude plugin marketplace add https://github.com/trongtrd/data-story-slide-deck.git#marketplace`, rồi `claude plugin install data-story-slide-deck@data-story-slide-deck`. Nhớ giữ nguyên phần `#marketplace` ở cuối địa chỉ: thiếu phần này, Claude Code trên Windows sẽ tải cả repo và báo lỗi `EPERM`. |
| **Codex** | Chạy `codex plugin marketplace add trongtrd/data-story-slide-deck`, rồi `codex plugin add data-story-slide-deck@data-story-slide-deck`. Cũng có thể clone repo và chạy `python 40_plugin/install.py`. |
| **Antigravity** | Clone repo rồi chạy `python 40_plugin/install.py`. |
| **ZCode** | Clone repo rồi chạy `python 40_plugin/install.py --target zcode`. |

Trình cài đặt tạo một môi trường Python riêng trong `~/.data-story-slide-deck`, chép các skill vào đúng thư mục của từng agent, rồi dựng thử một ví dụ. Khi gỡ bằng `--uninstall`, chỉ những gì trình cài đặt đã tạo mới bị xóa. Nếu bạn cài theo dạng plugin mà máy chưa có môi trường Python, skill sẽ báo và hướng dẫn cách tạo ngay lần dùng đầu tiên.

Cài xong, gửi tin nhắn trong phần [Bắt đầu bằng một tin nhắn](#bắt-đầu-bằng-một-tin-nhắn), bỏ câu đầu tiên.

---

## Vì sao có dự án này

Khi nhờ AI làm slide, bạn thường nhận được vài gạch đầu dòng đặt trên một mẫu có sẵn, biểu đồ ở dạng ảnh không sửa được, hoặc những con số đã lệch so với báo cáo. Bộ skill này làm theo cách khác.

| | |
|---|---|
| **Biểu đồ vẫn sửa được** | Đây là biểu đồ PowerPoint thực thụ, có số liệu bên trong: đổi một con số là cột thay đổi theo, muốn đổi kiểu dáng cũng được. Thử trên PowerPoint 16 cho Windows, cả 37 biểu đồ đều nguyên vẹn sau khi mở, sửa, lưu và mở lại. |
| **Số liệu truy được về nguồn** | Mỗi giá trị trên biểu đồ đều dẫn về một ô hoặc một dòng trong file của bạn, và được đối chiếu tự động trước khi dựng slide. |
| **Duyệt trước, dựng sau** | Có bốn bước duyệt: bối cảnh, mạch chuyện, phương án biểu đồ, cuối cùng là bộ slide đã dựng và soát. Nếu bước trước chưa được duyệt, hoặc bị sửa sau khi duyệt, bước sau sẽ không chạy. |
| **Có câu chuyện, không chỉ có số liệu** | Theo phương pháp *storytelling with data*, mỗi slide có một tiêu đề nêu thẳng kết luận. Chỉ đọc các tiêu đề cũng nắm được câu chuyện. Số liệu phụ để màu xám, chỉ điểm cần chú ý mới dùng màu nhấn. |
| **Kiểm tra bằng chương trình** | Hai lệnh `validate` và `qa` cho kết quả đạt hay không đạt, không dựa vào cảm nhận. Trên Windows có PowerPoint, từng khung chữ được đo để phát hiện chữ bị cắt hoặc chồng lên nhau. |
| **Những gì máy không kiểm tra được** | Máy không biết câu chuyện có hợp với người nghe hay không, cũng không kiểm tra nhãn bên trong biểu đồ, hình ảnh và cách slide hiển thị trên PowerPoint cho Mac. Bạn cần tự xem những phần này ở bước duyệt cuối (G4). |

Ngoài `output/presentation.pptx` và bản HTML, bạn còn có hồ sơ của các bước duyệt (`context_brief.md`, `storyline.md`, `slide_spec.yaml`, `review_report_g4.md`) và ảnh kiểm tra xuất từ chính file `.pptx`.

---

## Slide mẫu

Các slide dưới đây lấy từ những bộ slide dùng để đánh giá trong [`50_evals/runs/`](./50_evals/runs/). Tình huống, công ty và số liệu đều là giả định. Bộ Editorial được xuất ảnh bằng PowerPoint. Các bộ còn lại xuất bằng LibreOffice, để có thể so sánh kết quả kiểm tra tự động giữa các hệ điều hành.

<table>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_04.png" alt="Hai biểu đồ cột đặt cạnh nhau, so sánh lợi ích và công sức, kèm dòng đề xuất"><br><b>Lợi ích và công sức đặt cạnh nhau,</b> kèm quyết định</td>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_05.png" alt="Bảng nhiệt thể hiện điểm đánh giá các cửa hàng"><br><b>Bảng nhiệt</b></td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/showcase_en_coffee_editorial/renders/slide_14.png" alt="Biểu đồ chấm thể hiện thời gian chờ theo khung giờ trong ngày"><br><b>Biểu đồ chấm:</b> mỗi cửa hàng là một chấm</td>
    <td width="50%"><img src="50_evals/runs/bench_en_nurse_staffing/renders/slide_03.png" alt="Nhiều biểu đồ nhỏ thể hiện điểm năng lực theo từng đơn vị"><br><b>Nhiều biểu đồ nhỏ</b> dùng chung một thang đo</td>
  </tr>
  <tr>
    <td width="50%"><img src="50_evals/runs/bench_en_software_1plus4/renders/slide_01.png" alt="Biểu đồ cột chồng thể hiện doanh thu theo sản phẩm, dùng bộ màu xanh dương"><br><b>Cột chồng</b> với bộ màu xanh dương</td>
    <td width="50%"><img src="50_evals/runs/bench_vi_briefing_no_ask/renders/slide_06.png" alt="Slide tiếng Việt: biểu đồ thanh chồng hai phía theo quy mô hợp tác xã"><br><b>Slide tiếng Việt:</b> thanh chồng hai phía, có tổng ở mỗi bên</td>
  </tr>
</table>

---

## Cách hoạt động

```mermaid
flowchart LR
    IN["Báo cáo và<br/>số liệu của bạn"] --> G1["G1<br/>Bối cảnh"]
    G1 --> G2["G2<br/>Mạch chuyện"]
    G2 --> G3["G3<br/>Phương án biểu đồ"]
    G3 --> G4["G4<br/>Dựng và soát"]
    G4 --> OUT["Bộ slide<br/>.pptx + .html"]
```

| Bước duyệt | Bạn duyệt điều gì | File |
|---|---|---|
| **G1 Bối cảnh** | Ai là người quyết định, họ cần làm gì, và thông điệp chính (Big Idea) gói trong một câu | `context_brief.md` |
| **G2 Mạch chuyện** | Diễn biến câu chuyện và tiêu đề nêu kết luận của từng slide | `storyline.md` |
| **G3 Phương án biểu đồ** | 2–3 lựa chọn cho mỗi slide, kèm giải thích mỗi lựa chọn làm nổi bật điều gì và khiến điều gì khó thấy | phần phương án biểu đồ trong `storyline.md`, kèm bản nháp `slide_spec.yaml` |
| **G4 Dựng và soát** | Bộ slide dựng từ `slide_spec.yaml`, đã xuất ảnh, soát lỗi và chỉnh bố cục. Bạn là người quyết định cuối cùng | `output/`, `renders/` và `review_report_g4.md` |

Cả quy trình tuân theo bốn nguyên tắc:

1. **Agent soạn, bạn quyết.** Agent không tự đoán người nghe là ai mà sẽ hỏi bạn, mỗi lượt tối đa bốn câu, câu nào cũng có sẵn gợi ý.
2. **Nội dung trước, hình thức sau.** Khi bước trước chưa được duyệt hoặc đã bị sửa, bước sau không chạy.
3. **Sản phẩm sửa được.** Biểu đồ nằm trong file dưới dạng biểu đồ PowerPoint, không phải ảnh dán vào.
4. **Không cần cài thêm phông.** Slide dùng phông có sẵn trên máy (Aptos, hoặc Arial nếu thiếu). Năm bộ màu đã được kiểm tra để người mù màu vẫn phân biệt được, in đen trắng hay chiếu lên màn hình vẫn rõ. Giao diện và phông chữ theo thương hiệu thì bạn tự chỉnh thêm.

Nhiệm vụ của từng skill có trong phần [Chọn skill phù hợp](#chọn-skill-phù-hợp).

---

## Có hợp với bạn không?

| Nhu cầu của bạn | Nên dùng? | Lý do |
|---|---|---|
| Có báo cáo kèm số liệu, cần slide để trình quyết định hoặc gửi đọc trước cuộc họp | Nên | Đây là mục đích chính của bộ skill. |
| Cần biểu đồ sửa được trong PowerPoint | Nên | Số liệu nằm sẵn bên trong biểu đồ. |
| Muốn duyệt bối cảnh, mạch chuyện và biểu đồ trước khi dựng slide | Nên | Quy trình có bốn bước duyệt và không cho bỏ qua bước nào. |
| Làm slide tiếng Việt hoặc tiếng Anh | Nên | Đã có quy tắc về tiêu đề và trình bày chữ cho hai ngôn ngữ này. |
| Làm slide tiếng Trung, Nhật, Hàn, Tây Ban Nha hoặc Bồ Đào Nha | Cân nhắc | Vẫn làm được, nhưng chưa có quy tắc riêng cho các ngôn ngữ này, tiêu đề chưa được kiểm tra tự động và chúng tôi chưa thử lần nào. Bạn cần tự xem lại tiêu đề, chỗ xuống dòng và phông chữ. |
| Cần giao diện thương hiệu, phông riêng hoặc màu trang trí | Chưa có sẵn | Bộ skill chỉ có một kiểu thiết kế đơn giản và năm bộ màu. Bạn có thể lấy màu thương hiệu làm màu nhấn, phần còn lại tự chỉnh sau khi nhận file. |
| Có con số nhưng không có file nguồn để đối chiếu | Không | Mỗi giá trị trên biểu đồ phải dẫn về được một ô hoặc một dòng trong file của bạn. |
| Muốn nhận ngay slide hoàn chỉnh, không cần xem lại | Không | Agent chỉ soạn thảo; bạn vẫn phải xem và duyệt ở G4. |
| Cần HTML làm sản phẩm chính | Chưa | HTML chỉ là bản đi kèm, phần trình bày chữ được kiểm tra ít chặt chẽ hơn. |

Với slide tiếng Việt, tiêu đề nên dài khoảng 8–16 chữ, và từ ghép không bị tách đôi khi xuống dòng.

---

## Đánh giá

Bảy bộ slide tiếng Anh và tiếng Việt được chấm theo thang 100 điểm, chỉ tính những tiêu chí máy kiểm tra được. Dù đạt điểm tối đa, bộ slide cũng chỉ chắc chắn ổn về mặt kỹ thuật; câu chuyện đã đúng hay chưa vẫn do bạn đánh giá. Tiêu chí chấm, kết quả các lần chạy với agent và lệnh kiểm tra đều có trong [`50_evals/README.md`](./50_evals/README.md) (tiếng Anh).

---

## Hỏi đáp

<details>
<summary><b>Mở bằng Keynote hoặc Google Slides được không?</b></summary>

Biểu đồ theo chuẩn của PowerPoint, nhưng đến nay chúng tôi mới thử trên PowerPoint 16 cho Windows và LibreOffice. Keynote và Google Slides chưa được thử.
</details>

<details>
<summary><b>Có cần API key hay kết nối internet không?</b></summary>

Bạn không cần thêm API key: các skill chạy ngay trong agent bạn đang dùng, còn các script Python chạy trên máy của bạn. Internet chỉ cần khi cài đặt, và khi chính agent của bạn cần mạng để hoạt động.
</details>

<details>
<summary><b>Dùng màu và phông chữ của công ty được không?</b></summary>

Màu thì được: hãy nói với agent ở bước G1, agent sẽ lấy một màu thương hiệu làm màu nhấn và kiểm tra độ tương phản. Phông riêng cũng dùng được, miễn là máy nào mở slide cũng đã cài phông đó. Hiện chưa hỗ trợ file mẫu `.potx` của công ty.
</details>

<details>
<summary><b>Sao agent hỏi nhiều thế?</b></summary>

Vì agent không tự đoán người nghe là ai hay họ cần quyết định điều gì. Mỗi lượt có tối đa bốn câu, câu nào cũng kèm gợi ý, nên nếu thấy hợp lý bạn chỉ cần đồng ý rồi đi tiếp.
</details>

<details>
<summary><b>Bỏ qua một bước duyệt được không?</b></summary>

Không. Bước trước chưa được duyệt thì bước sau không chạy, và bộ slide chỉ hoàn tất khi bạn đồng ý ở G4.
</details>

---

## Cấu trúc repo

```text
data-story-slide-deck/
├── README.md, AGENTS.md    # cho người đọc / cho AI agent
├── 00_admin/               # tiến độ, lộ trình, việc tồn đọng, quyết định, quy ước
├── 10_sources/SOURCES.md   # các nguồn đã nghiên cứu (ghi chép không công khai)
├── 20_knowledge/           # 93 thẻ kiến thức mà các skill áp dụng
├── 30_design/              # quy trình và cấu trúc các file trung gian
├── 40_plugin/              # sản phẩm: skill, script, trình cài đặt
└── 50_evals/               # bộ slide đánh giá, tiêu chí chấm, script kiểm thử
```

Muốn đóng góp, hãy sửa trong `20_knowledge/` và `30_design/`, đừng sửa bản sao của chúng trong `40_plugin/`; script `50_evals/scripts/sync_plugin_resources.py` sẽ cập nhật các bản sao đó. **AI agent tham gia phát triển repo này cần bắt đầu từ [`AGENTS.md`](./AGENTS.md).**

---

## Giấy phép và nguồn tham khảo

Mã nguồn theo giấy phép Apache-2.0 ([`LICENSE`](./LICENSE)). Thẻ kiến thức, skill, đặc tả, tài liệu và ví dụ theo giấy phép CC BY 4.0 ([`LICENSE-CONTENT`](./LICENSE-CONTENT)).

Phương pháp ở đây dựa trên sách, bài viết và tài liệu *SWD + AI Primer* của **Cole Nussbaumer Knaflic** và nhóm **storytelling with data** ([storytellingwithdata.com](https://www.storytellingwithdata.com/)). Các nguồn bổ sung được ghi trong [`NOTICE`](./NOTICE). Toàn bộ thẻ kiến thức và skill do dự án tự viết lại; repo không kèm văn bản, hình ảnh hay PDF gốc. Đây là dự án độc lập, không liên kết với storytelling with data và cũng không được nhóm này bảo trợ.
