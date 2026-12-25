# TEAM MEMORY — `team-tu-vi-bat-tu-than-so-hoc` (Team 16: Chiêm Tinh & Phong Thủy — Tử Vi, Bát Tự, Thần Số Học & Thiên Kỷ Nghê Hải Hạ)

- **Trưởng nhóm (`LEADER`):** `destiny-chart-engineer`
- **Thành viên (`MEMBER`):** `destiny-tuvi-battu-master`, `destiny-numerology-advisor`, `destiny-fengshui-iching-master`
- **Kiểm toán độc lập 13 bước (`INDEPENDENT_AUDITOR`):** `destiny-qa-auditor`
- **Động cơ tất định:** `skills\tu-vi-bat-tu-than-so-hoc\scripts\destiny_pipeline.py` & `qa_dossier_auditor.py`
- **Sub-skill Thiên Kỷ:** `plugins\team-tu-vi-bat-tu-than-so-hoc\skills\phong-thuy-thien-ky-nghe-hai-ha\SKILL.md`

## Bài học tích lũy (Learned Patterns)
- `[2026-11-28]` **Nguồn sự thật duy nhất (`facts_*.json`):** Mọi ca luận giải phải chạy `destiny_pipeline.py` trước (cấm LLM tự đổi lịch hay tự an sao); mọi hồ sơ xuất ra phải qua `qa_dossier_auditor.py` đạt `Exit code 0`.
- `[2026-11-28]` **Tách bạch 3 tầng sao & 24 Tiết Khí:** Tuyệt đối không gộp Sao Xung Chiếu/Tam Hợp vào chung ngoặc đơn với Sao Tọa Thủ; Trụ Tháng Bát Tự cắt theo đúng giờ giao 24 Tiết Khí của `lunar_python`.
- `[2026-11-28]` **Tách dữ liệu riêng tư Local vs Public Git:** Hồ sơ gia đình/cá nhân thật chỉ lưu ở thư mục dự án cục bộ & `local_private_vault.md` (tự động loại trừ khi đồng bộ lên kho Git Public).
- `[2026-12-25]` **Tích hợp bộ Thiên Kỷ (Thầy Nghê Hải Hạ) từ 3 repo MIT/CC BY 4.0:** Đã bổ sung 3 tài liệu Việt hóa (`05..07-nghe-hai-ha-*.md`), Sub-skill `phong-thuy-thien-ky-nghe-hai-ha` và Subagent thứ 5 `destiny-fengshui-iching-master` (Dương Trạch 64 Cục Hậu Thiên Bát Quái, Kinh Dịch 64 Quẻ, Tam Tài, Tiểu Lục Nhâm & Tử Vi Thiên Cơ Đạo), giữ nguyên 100% động cơ tất định `destiny_pipeline.py`.
