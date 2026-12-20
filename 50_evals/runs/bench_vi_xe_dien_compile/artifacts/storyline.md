---
artifact_type: storyline
schema_version: '1.0'
context_brief_ref: artifacts/context_brief.md
checkpoint_g2_status: approved
checkpoint_g3_status: approved
deck_language: vi
language_rule_card: LANG-VI
token_limit_type: syllables
hard_token_ceiling: 20
pruned_analyst_artifacts:
- item: Khảo sát tài xế trong đợt chạy thử
  disposition: speaker_notes
  reason: Không ảnh hưởng tới quyết định ngân sách; trả lời khi được hỏi.
- item: Cách ước tính quãng đường của từng xe
  disposition: speaker_notes
  reason: Ba phương án dùng chung một quãng đường nên không đổi thứ hạng.
narrative_architecture:
  arc_model: five_part_arc
  core_narrative_tension: Đội xe xăng tốn 4,4 tỷ đồng mỗi năm, còn thuê ngoài trông nhẹ vốn nhưng không phải là cách rẻ nhất.
  evidence_before_indictment_verified: true
  withheld_indictment_slide_number: 4
  climax_design:
    slide_numbers:
    - 3
    human_or_operational_peak: Cả sáu tuyến nội thành chạy trọn ngày với một lần sạc.
    financial_or_strategic_peak: Xe điện tốn ít hơn xe xăng 1,2 tỷ đồng mỗi năm.
  skeptic_objection_slides:
  - slide_number: 3
    target_skeptic: Chị Vân (Giám đốc tài chính)
    objection_neutralized: Đã tính khấu hao và lãi vay, xe điện vẫn rẻ hơn thuê ngoài 0,8 tỷ đồng mỗi năm.
decision_audit:
  constraints:
  - item: Giá điện
    kind: constraint
    effect: Mỗi 1.000 đồng/kWh tăng thêm làm chi phí đội xe điện tăng 0,4 tỷ đồng mỗi năm.
    value: 0.4
    source_cell_ref: source_report.md!Độ nhạy theo giá điện
    placement: main
  strongest_alternative:
    option: Thuê ngoài toàn bộ tuyến nội thành
    result: Không cần vốn đầu tư, tốn 4,0 tỷ đồng mỗi năm.
    value: 4.0
    source_cell_ref: option_cost.csv!R3C2
    placement: main
  flip_point:
    input: Giá điện (đồng/kWh)
    value: 4000
    basis: Chi phí xe điện 3,2 + 0,4 x 2 = 4,0 tỷ đồng, bằng thuê ngoài.
    placement: main
  range:
    metric: Tiết kiệm mỗi năm so với xe xăng (tỷ đồng)
    low: 0.8
    base: 1.2
    high: 1.2
    basis: Cơ sở 4,4 - 3,2; mức thấp ở giá điện 3.000 đồng/kWh là 4,4 - 3,6; nguồn không có mức cao hơn.
    placement: main
  gates_placement: appendix
  gates:
  - metric: Chi phí cả đội xe điện (tỷ đồng mỗi năm)
    threshold: 3.6
    when: Sau sáu tháng
    response: Dừng mua thêm xe.
    basis: Điểm kiểm tra của báo cáo.
    placement: appendix
  - metric: Giá điện (đồng/kWh)
    threshold: 4000
    when: Hằng quý
    response: Xem lại phương án thuê ngoài.
    basis: Điểm lật.
    placement: appendix
unit_map:
- unit: answer
  slides:
  - 5
- unit: price_condition
  slides:
  - 4
  - 5
- unit: saving
  slides:
  - 3
- unit: cost_ranking
  slides:
  - 3
- unit: battery
  slides:
  - 3
- unit: outsourcing
  slides:
  - 3
- unit: range
  slides:
  - 2
- unit: cost_gate
  slides:
  - 6
- unit: drivers
  omitted: true
  reason: Không ảnh hưởng tới quyết định ngân sách; nhắc khi được hỏi.
- unit: price_gate
  slides:
  - 6
corrections:
- location: source_report.md!Kết luận
  old: 1,5 tỷ đồng
  new: 1,2 tỷ đồng
  evidence: 'Bảng chi phí của chính báo cáo (option_cost.csv): 4,4 - 3,2 = 1,2 tỷ đồng mỗi năm.'
  affected_slides:
  - 3
claim_checks:
- unit: saving
  claim: Đội xe điện tiết kiệm 1,5 tỷ đồng mỗi năm so với xe xăng
  rows:
  - option_cost.csv!R2C2,R4C2
  verdict: contradicted
- unit: cost_ranking
  claim: Xe điện rẻ nhất với 3,2 tỷ đồng mỗi năm
  rows:
  - option_cost.csv!R2C2:R4C2
  verdict: supported
- unit: range
  claim: Tuyến dài nhất chạy 132 km mỗi ngày
  rows:
  - routes.csv!R2C2:R7C2
  verdict: supported
- unit: outsourcing
  claim: tốn hơn xe điện 0,8 tỷ đồng mỗi năm
  rows:
  - option_cost.csv!R2C2:R3C2
  verdict: supported
g2_gate_audit:
  G2_1_analyst_process_pruning: pass
  G2_2_complete_narrative_arc: pass
  G2_3_evidence_before_indictment: pass
  G2_4_horizontal_logic_verified: pass
  G2_5_actionable_insight_over_narration: pass
  G2_6_two_pass_compression_and_lang: pass
approvals:
  G2:
    approved_by: Benchmark fixture (simulated user approval)
    approved_at: '2026-12-19T16:26:41Z'
    content_sha256: 6242dcb2c3e6f8e10e9a57f4a72f4492d2447fe0448800150fdf22a5403c5468
  G3:
    approved_by: Benchmark fixture (simulated user approval)
    approved_at: '2026-12-19T16:26:41Z'
    content_sha256: 676bd4dc2814f57bf3be4dc6d9bc27debff5e50253db6be725b53b15b3fe7fdb
---

# Checkpoint G2 & G3 — Storyline, Horizontal Logic & Visual Plan (`PRIN-AI-005` benchmark)

## 1. Analyst-Process Pruning Log (`G2.1` — `PRIN-STR-002`, `ANTI-AI-002`)
| Raw Exploratory Artifact | Disposition | Pruning Rationale |
|---|---|---|
| Khảo sát tài xế trong đợt chạy thử | `speaker_notes` | Không ảnh hưởng tới quyết định ngân sách; trả lời khi được hỏi. |
| Cách ước tính quãng đường của từng xe | `speaker_notes` | Ba phương án dùng chung một quãng đường nên không đổi thứ hạng. |

## 2. Narrative Arc & Tension Architecture (`G2.2`, `G2.3` — `PRIN-STR-003`, `PAT-STR-001`, `PAT-STR-002`)
- **Core `Narrative Tension`:** Đội xe xăng tốn 4,4 tỷ đồng mỗi năm, còn thuê ngoài trông nhẹ vốn nhưng không phải là cách rẻ nhất.

## 3. Standalone `Horizontal Logic` Readout (`G2.4` — `PRIN-STR-004`)
1. **[Plot]** Nhiên liệu là khoản lớn nhất của đội xe xăng, 2,1 tỷ đồng mỗi năm. *(15 syllables)*
2. **[Rising Action]** Cả sáu tuyến nội thành đều nằm trong tầm chạy của một lần sạc. *(14 syllables)*
3. **[Climax]** Xe điện tiết kiệm 1,2 tỷ đồng mỗi năm so với xe xăng. *(13 syllables)*
4. **[Falling Action]** Xe điện rẻ nhất khi giá điện còn dưới 4.000 đồng/kWh. *(11 syllables)*
5. **[Resolution]** Duyệt chuyển 24 xe sang xe điện khi giá điện còn dưới 4.000 đồng/kWh. *(14 syllables)*
6. **[Appendix]** Hai mốc kiểm tra cho biết khi nào nên dừng hoặc đổi phương án. *(14 syllables)*

## 4. Two-Pass Title Compression & Storyboard Matrix (`G2.5`, `G2.6` — `PAT-TTL-001`)
| Slide # | Arc Stage | Analytical Question | Pass 1 Verbose Draft | Pass 2 Final `Takeaway Title` | Tokens | Stakeholder |
|:-:|---|---|---|---|:-:|---|
| **1** | `Plot` | Đội xe xăng đang tốn tiền vào đâu? | *Trong 4,4 tỷ đồng mà đội xe xăng nội thành tốn mỗi năm, nhiên liệu là khoản lớn nhất với 2,1 tỷ đồng.* | **Nhiên liệu là khoản lớn nhất của đội xe xăng, 2,1 tỷ đồng mỗi năm.** | `15` | Anh Khải (Tổng giám đốc) |
| **2** | `Rising Action` | Xe điện có chạy hết các tuyến nội thành trong ngày không? | *Tuyến dài nhất chạy 132 km mỗi ngày trong khi xe điện chạy được 160 km mỗi lần sạc, nên không tuyến nào phải sạc giữa ngày.* | **Cả sáu tuyến nội thành đều nằm trong tầm chạy của một lần sạc.** | `14` | Anh Khải (Tổng giám đốc) |
| **3** | `Climax` | Phương án nào rẻ nhất trên cùng quãng đường? | *Tính đủ năng lượng, bảo dưỡng, khấu hao và lãi vay, đội xe điện tốn 3,2 tỷ đồng mỗi năm, ít hơn xe xăng 1,2 tỷ đồng và ít hơn thuê ngoài 0,8 tỷ đồng.* | **Xe điện tiết kiệm 1,2 tỷ đồng mỗi năm so với xe xăng.** | `13` | Chị Vân (Giám đốc tài chính) |
| **4** | `Falling Action` | Giá điện đến mức nào thì xe điện không còn rẻ nhất? | *Chi phí đội xe điện tăng theo giá điện và bằng phương án thuê ngoài khi giá điện chạm 4.000 đồng/kWh.* | **Xe điện rẻ nhất khi giá điện còn dưới 4.000 đồng/kWh.** | `11` | Chị Vân (Giám đốc tài chính) |
| **5** | `Resolution` | Ban giám đốc cần duyệt điều gì? | *Đề nghị ban giám đốc phê duyệt chuyển 24 xe giao hàng nội thành sang xe điện trong năm 2027, với điều kiện giá điện còn dưới 4.000 đồng/kWh.* | **Duyệt chuyển 24 xe sang xe điện khi giá điện còn dưới 4.000 đồng/kWh.** | `14` | Anh Khải (Tổng giám đốc) |
| **6** | `Appendix` | Khi nào nên dừng hoặc đổi phương án? | *Bản phân tích đặt hai mốc kiểm tra để dừng mua thêm xe hoặc xem lại phương án thuê ngoài.* | **Hai mốc kiểm tra cho biết khi nào nên dừng hoặc đổi phương án.** | `14` | Anh Khải (Tổng giám đốc) |

## 5. Checkpoint G3 — Visual & Layout Trade-Off Plan (`PAT-VIS-001`, `PAT-DSN-001`)
| Slide # | Final `Takeaway Title` | Rejected Option | Selected Option & Trade-Off | Layout |
|:-:|---|---|---|---|
| **1** | **Nhiên liệu là khoản lớn nhất của đội xe xăng, 2,1 tỷ đồng mỗi năm.** | Biểu đồ tròn (`Rejected`) | **Biểu đồ thanh ngang xếp theo giá trị** — *Shows:* Khoản nào lớn nhất trong chi phí hiện nay. *Obscures:* Biến động theo tháng. | `one_sided_right_text` |
| **2** | **Cả sáu tuyến nội thành đều nằm trong tầm chạy của một lần sạc.** | Bản đồ tuyến (`Rejected`) | **Biểu đồ thanh ngang xếp theo quãng đường** — *Shows:* Tuyến dài nhất so với tầm chạy của xe. *Obscures:* Quãng đường theo từng ngày trong tuần. | `one_sided_right_text` |
| **3** | **Xe điện tiết kiệm 1,2 tỷ đồng mỗi năm so với xe xăng.** | Biểu đồ cột chồng theo khoản mục (`Rejected`) | **Biểu đồ thanh ngang ba phương án** — *Shows:* Thứ hạng và khoảng chênh giữa ba phương án. *Obscures:* Cơ cấu chi phí của từng phương án. | `one_sided_right_text` |
| **4** | **Xe điện rẻ nhất khi giá điện còn dưới 4.000 đồng/kWh.** | Bảng chi phí theo giá điện (`Rejected`) | **Biểu đồ đường ba phương án theo giá điện** — *Shows:* Mức giá điện làm xe điện ngang với thuê ngoài. *Obscures:* Khả năng giá điện đạt từng mức. | `one_sided_right_text` |
| **5** | **Duyệt chuyển 24 xe sang xe điện khi giá điện còn dưới 4.000 đồng/kWh.** | — | Statement slide (no chart) | `statement_or_transition` |
| **6** | **Hai mốc kiểm tra cho biết khi nào nên dừng hoặc đổi phương án.** | Danh sách gạch đầu dòng (`Rejected`) | **Bảng hai mốc với ngưỡng, thời điểm và cách xử lý** — *Shows:* Theo dõi gì, khi nào và làm gì tiếp. *Obscures:* Khả năng vượt từng ngưỡng. | `data_table` |

## 6. `CHK-REV-001` Part B Gate Checklist
- [x] **`G2.1`**–**`G2.6`** passed; Section 5 confirmed at `G3`.
