---
artifact_type: context_brief
schema_version: '1.0'
checkpoint_gate: G1
status: approved
communication_mode: explanatory
source_inputs:
- path: inputs/source_report.md
  type: document
  verified: true
- path: inputs/petrol_cost.csv
  type: dataset
  verified: true
- path: inputs/option_cost.csv
  type: dataset
  verified: true
- path: inputs/routes.csv
  type: dataset
  verified: true
- path: inputs/price_sensitivity.csv
  type: dataset
  verified: true
entry: compile
decision_units:
- id: answer
  kind: answer
  critical: true
  source_location: source_report.md!Kết luận
  text: Nên chuyển 24 xe giao hàng nội thành sang xe điện trong năm 2027.
- id: price_condition
  kind: condition
  critical: true
  source_location: source_report.md!Kết luận
  text: Khuyến nghị này đúng khi giá điện còn dưới 4.000 đồng/kWh.
- id: saving
  kind: claim
  critical: true
  source_location: source_report.md!Kết luận
  text: Đội xe điện tiết kiệm 1,5 tỷ đồng mỗi năm so với xe xăng.
- id: cost_ranking
  kind: claim
  critical: true
  source_location: source_report.md!So sánh chi phí
  text: Xe điện rẻ nhất với 3,2 tỷ đồng mỗi năm, tiếp theo là thuê ngoài 4,0 tỷ đồng và xe xăng 4,4 tỷ đồng.
- id: battery
  kind: claim
  critical: true
  source_location: source_report.md!So sánh chi phí
  text: Chi phí thay pin sau năm thứ bảy chưa rõ nên chưa tính vào bảng.
- id: range
  kind: claim
  critical: true
  source_location: source_report.md!Khả năng vận hành
  text: Tuyến dài nhất chạy 132 km mỗi ngày, dưới tầm chạy 160 km của một lần sạc.
- id: outsourcing
  kind: alternative
  critical: true
  source_location: source_report.md!So sánh chi phí
  text: Thuê ngoài không cần vốn đầu tư nhưng tốn hơn xe điện 0,8 tỷ đồng mỗi năm.
- id: cost_gate
  kind: gate
  critical: true
  source_location: source_report.md!Điểm kiểm tra
  text: Sau sáu tháng, dừng mua thêm xe nếu chi phí cả đội vượt 3,6 tỷ đồng mỗi năm.
- id: drivers
  kind: claim
  critical: false
  source_location: source_report.md!Khả năng vận hành
  text: Trong đợt chạy thử, 17 trong 20 tài xế thích xe điện hơn.
- id: price_gate
  kind: gate
  critical: false
  source_location: source_report.md!Điểm kiểm tra
  text: Hằng quý, xem lại phương án thuê ngoài nếu giá điện chạm 4.000 đồng/kWh.
source_left_out:
- source_location: source_report.md!So sánh chi phí
  text: Ba phương án được tính trên cùng quãng đường
  reason: Cơ sở tính của bảng chi phí; có ở slide 3.
- source_location: source_report.md!So sánh chi phí
  text: đã gồm năng lượng, bảo dưỡng, khấu hao và lãi vay
  reason: Cơ sở tính của bảng chi phí; có ở slide 3.
- source_location: source_report.md!So sánh chi phí
  text: Đội xe xăng hiện tốn 2,1 tỷ đồng nhiên liệu
  reason: Chi tiết của chi phí xe xăng; không đổi quyết định.
- source_location: source_report.md!Độ nhạy theo giá điện
  reason: Biểu đồ slide 4 cho thấy cả bốn mức giá điện.
audience_map:
  room_summary: Họp ngân sách năm 2027 của ban giám đốc
  meeting_date: Tháng 11/2026
  presenter: Chị Thảo, Trưởng nhóm phân tích vận tải
  primary_decision_maker:
    name_or_role: Anh Khải (Tổng giám đốc)
    decision_authority: Phê duyệt ngân sách đầu tư xe năm 2027
    core_priority: Giảm chi phí giao hàng mà không làm gián đoạn tuyến nội thành
  allies_and_champions:
  - name_or_role: Chị Thảo (Trưởng nhóm phân tích vận tải)
    priority: Đội xe nội thành có chi phí thấp và ổn định
    evidence_needed: Chi phí mỗi năm của ba phương án trên cùng quãng đường
  skeptics_and_veto_holders:
  - name_or_role: Chị Vân (Giám đốc tài chính)
    core_bias_or_fear: Muốn thuê ngoài để không phải bỏ vốn mua xe.
    required_reframe_or_proof: Slide 3 đặt xe điện cạnh phương án thuê ngoài với đủ khấu hao và lãi vay.
action_contract:
  primary_action: Phê duyệt chuyển 24 xe giao hàng nội thành sang xe điện trong năm 2027.
  is_single_unbundled_action: true
  fallback_concession: Chuyển trước 8 xe ở hai quận trung tâm rồi quyết định phần còn lại sau sáu tháng.
strategic_stakes:
  benefits_of_action:
  - Chi phí đội xe giảm từ 4,4 xuống 3,2 tỷ đồng mỗi năm.
  - Mọi tuyến nội thành vẫn chạy trọn ngày với một lần sạc.
  risks_of_inaction:
  - Đội xe xăng tiếp tục tốn 4,4 tỷ đồng mỗi năm.
  - Nhiên liệu vẫn là khoản chi lớn nhất và biến động theo giá xăng.
  zero_generic_buzzwords_verified: true
big_idea:
  sentence: Chuyển đội xe nội thành sang xe điện sẽ giảm chi phí giao hàng mỗi năm khi giá điện còn dưới 4.000 đồng/kWh.
  point_of_view: Chuyển đội xe nội thành sang xe điện khi giá điện còn dưới 4.000 đồng/kWh
  stakes_clause: giảm chi phí giao hàng mỗi năm
  phrasing_mode: directional
  phrasing_rationale: Bản phân tích đã chốt kết luận kèm điều kiện giá điện; mức tiết kiệm xuất hiện ở slide 3 cùng bảng chi phí.
  sentence_count: 1
delivery_metadata:
  delivery_mode: standalone
  speaker_present: false
  target_format: pptx
  deck_language: vi
  language_rule_card: LANG-VI
brand_profile:
  organization_name: Siêu thị Vườn Xanh (hư cấu)
  typography:
    heading_font: Arial
    body_font: Arial
  palette:
    colour_kit: blue
    background_hex: '#FFFFFF'
    text_primary_hex: '#1F2937'
    greyscale_baseline_hex: '#9E9E9E'
    focal_accent_primary_hex: '#2B5C8F'
    focal_accent_secondary_hex: '#9FC4EE'
    colorblind_safe_verified: true
g1_gate_audit:
  G1_1_explanatory_mode: pass
  G1_2_stakeholder_decomposition: pass
  G1_3_unbundled_primary_action: pass
  G1_4_dual_sided_stakes: pass
  G1_5_single_sentence_big_idea: pass
  G1_6_delivery_and_language_meta: pass
approvals:
  G1:
    approved_by: Benchmark fixture (simulated user approval)
    approved_at: '2026-12-19T16:26:41Z'
    content_sha256: 651eaa87ab0c7c782f69398b40152d71f6084cade4cc83d1a22868e356ead1b3
---

# Checkpoint G1 — Context Brief (`PRIN-AI-005` benchmark: Siêu thị Vườn Xanh (hư cấu))

> Fictional scenario written for this project's benchmarks (`D-017`).

## 1. Audience & Skeptic Profile (`PRIN-CTX-001`, `PRIN-CTX-002`)
- **Primary Decision Maker:** Anh Khải (Tổng giám đốc) — Phê duyệt ngân sách đầu tư xe năm 2027.
- **Named Skeptics:**
  1. **Chị Vân (Giám đốc tài chính):** Muốn thuê ngoài để không phải bỏ vốn mua xe. Addressed by: Slide 3 đặt xe điện cạnh phương án thuê ngoài với đủ khấu hao và lãi vay.

## 2. Unbundled Action Hierarchy (`PRIN-CTX-003`)
- **`Primary Action`:** Phê duyệt chuyển 24 xe giao hàng nội thành sang xe điện trong năm 2027.
- **Fallback Concession:** Chuyển trước 8 xe ở hai quận trung tâm rồi quyết định phần còn lại sau sáu tháng.

## 3. The `Big Idea` (`PRIN-CTX-005`)
> **"Chuyển đội xe nội thành sang xe điện sẽ giảm chi phí giao hàng mỗi năm khi giá điện còn dưới 4.000 đồng/kWh."**
