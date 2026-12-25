---
name: phong-thuy-thien-ky-nghe-hai-ha
description: "Phong Thủy Dương Trạch 64 cục, Kinh Dịch 64 quẻ & Tử Vi Thiên Kỷ Thầy Nghê Hải Hạ: bố trí phòng ngủ-bếp-WC, hóa giải hung vận & Tam Tài."
---

# Phong Thủy Dương Trạch • Kinh Dịch 64 Quẻ • Tử Vi Thiên Kỷ (Thầy Nghê Hải Hạ)

<!-- JAVIS_TRIGGER_ARCHIVE_START -->
## Khi nào dùng (Triggers & Ngữ cảnh kích hoạt đầy đủ)

> Kích hoạt khi người dùng hỏi về hệ thống **Thiên Kỷ (天纪)** của **Thầy Nghê Hải Hạ (倪海厦 / Ni Haixia)**, xem **Phong Thủy Dương Trạch** (bố trí phòng ngủ theo vai vế gia đình Cha/Mẹ/Con trai/Con gái, vị trí bếp, phòng khách, nhà vệ sinh trung cung, khuyết góc, 64 Cục Dương Trạch Hậu Thiên Bát Quái, dùng Dương Trạch hóa giải 1/3 hung vận Tử Vi), luận **Tử Vi thực chiến Thiên Cơ Đạo** (Tam Phương Tứ Chính, Tứ Hóa, 12 cung ↔ tạng phủ Đông y, Mệnh Tướng đồng tham), tra **Kinh Dịch 64 Quẻ (Nhân Gian Đạo)**, phân tích quyết định theo **Tam Tài (Thiên–Địa–Nhân) & 6 Thời Vị**, hoặc xem nhanh **Tiểu Lục Nhâm**.
> TRIGGERS: "nghê hải hạ", "nghe hai ha", "ni haixia", "thiên kỷ", "thien ky", "tianji", "dương trạch", "duong trach", "phong thủy nhà ở", "phong thuy nha o", "64 cục dương trạch", "địa mạch đạo", "dia mach dao", "thiên cơ đạo", "thien co dao", "nhân gian đạo", "nhan gian dao", "kinh dịch 64 quẻ", "kinh dich", "tiểu lục nhâm", "tieu luc nham", "hậu thiên bát quái", "bố trí phòng ngủ bếp wc", "hóa giải hung vận bằng phong thủy".
<!-- JAVIS_TRIGGER_ARCHIVE_END -->

- **Nguồn gốc / Upstream Repos (MIT / CC BY 4.0):**
  - [`jonhnsonzz/nihaisha-tianji`](https://github.com/jonhnsonzz/nihaisha-tianji) (`MIT` — Thiên Kỷ 24 bài giảng: Thiên Đạo, Địa Mạch Đạo, Nhân Gian Đạo, Thiên Kỷ–Nhân Kỷ)
  - [`Renhuai123/ziwei-doushu`](https://github.com/Renhuai123/ziwei-doushu) (`MIT` + `Dataset CC BY 4.0` — Cấu trúc học thuật Thiên Kỷ & 64 Quẻ)
  - [`zenoyang-ai/nihaixia-tianji-skill`](https://github.com/zenoyang-ai/nihaixia-tianji-skill) (`MIT` — Khung phân tích Tam Tài & Tiểu Lục Nhâm)

## 1. Thiết Luật Chống Ảo Giác & Giới Hạn Ứng Dụng

1. **Khóa Dữ Kiện Thực Tế (`Hard Stop Chốt 1B`):**
   - Xem **Phong Thủy Dương Trạch**: bắt buộc có **mặt bằng/vị trí phòng thật + hướng Bắc la bàn thật + danh sách vai vế từng thành viên** (không tự đoán hướng nhà).
   - Xem **Tử Vi Thiên Kỷ** hoặc **Tiểu Lục Nhâm theo ngày hiện tại**: bắt buộc chạy Python313 (`destiny_pipeline.py` hoặc `lunar_python`) — cấm LLM tự đổi lịch Âm/Dương hay tự an sao.
2. **Triết Lý `2/3 > 1/3` & Không Mê Tín:**
   - Trình bày 4 lớp rõ ràng: *Dữ kiện thực tế → Lập quẻ / Cấu trúc → Khuynh hướng cần lưu ý → Phương án điều chỉnh thực tiễn*.
   - Cấm lời phán cực đoan `0%`/`100%` hoặc hù dọa chết chóc; mọi nội dung tạng phủ sức khỏe chỉ mang tính tham khảo dưỡng sinh, không thay thế bác sĩ chuyên khoa.

## 2. Bản Đồ 3 Tài Liệu Tham Chiếu Cốt Lõi (Dùng Chung Trong `skills/tu-vi-bat-tu-than-so-hoc/references/`)

| Mảng Thiên Kỷ | Tệp Tài Liệu Chuẩn Tiếng Việt | Khi nào đọc |
| :--- | :--- | :--- |
| **Thiên Cơ Đạo (Tử Vi + Diện Tướng + Tạng Phủ)** | `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\references\05-nghe-hai-ha-thien-co-dao-tu-vi-thuc-chien.md` | Giải lá số Tử Vi 9 bước phái Nghê Hải Hạ, 14 chính tinh, Tứ Hóa, 14 cách cục, 12 địa chi ↔ tạng phủ. |
| **Địa Mạch Đạo (Dương Trạch 64 Cục & Hóa Giải)** | `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\references\06-nghe-hai-ha-dia-mach-dao-duong-trach-phong-thuy.md` | Khám nhà ở, áp lưới 9 cung Hậu Thiên Bát Quái, tra 64 cục phòng ngủ–bếp–WC–phòng khách–bàn học/làm việc. |
| **Nhân Gian Đạo (Kinh Dịch 64 Quẻ & Tiểu Lục Nhâm)** | `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\references\07-nghe-hai-ha-nhan-gian-dao-kinh-dich-64-que.md` | Tra đủ 64 quẻ Kinh Dịch xử thế, gỡ rối quyết định bằng Tam Tài + 6 Thời Vị, hoặc bấm Tiểu Lục Nhâm. |

## 3. Luồng Phối Hợp Với Team 16
- **Gọi độc lập (chỉ xem nhà ở / phong thủy / Kinh Dịch):** Kích hoạt trực tiếp **`destiny-fengshui-iching-master`** (Subagent thứ 5 của Team 16) → trả báo cáo Dương Trạch / Kinh Dịch sạch sẽ, thực tế.
- **Gọi kết hợp trọn bộ Tử Vi + Bát Tự + Phong Thủy Hóa Giải:** `destiny-chart-engineer` chạy `destiny_pipeline.py` xuất `facts_*.json` → `destiny-tuvi-battu-master` luận Tử Vi–Bát Tự → `destiny-fengshui-iching-master` bổ sung phương án **Dương Trạch Hóa Giải 1/3 Hung Vận** (tùy chọn xuất file `10_Phong_Thuy_Duong_Trach_Va_Kinh_Dich_Thien_Ky.md`) → `destiny-qa-auditor` kiểm toán độc lập + Scorecard iFixAi.
