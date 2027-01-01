---
name: tu-vi-bat-tu-tsh-sop
description: "SOP Team 16 V3.2 (Tử Vi, Bát Tự 24 Tiết Khí, Thần Số Học & Thiên Kỷ): luôn xuất full + 100% PDF, hỏi làm video 1080p Free/Pro & QA."
---

# SOP TEAM 16 — CHIÊM TINH & PHONG THỦY: TỬ VI • BÁT TỰ • THẦN SỐ HỌC • THIÊN KỶ NGHÊ HẢI HẠ (`SOP V3.2`)

## 1. Luồng Phối Hợp 5 Subagent Khép Kín (SOP V3.2: Luôn Full + `100%` PDF → Hỏi Làm Video `8–10p` Free/Pro)
```text
[Luồng A — Đầy đủ Tử Vi + Bát Tự + Thần Số Học + Phong Thủy + 100% PDF (MẶC ĐỊNH LUÔN XUẤT FULL)]
[1. destiny-chart-engineer (LEADER)]         -> Kiểm đủ 4 dữ kiện (Hard Stop) -> Chạy destiny_pipeline.py -> Xuất facts_*.json + 01_Ho_So_Goc + Tinh bàn HTML + 16 ảnh mũi tên đỏ
             │
             ▼
[2. destiny-tuvi-battu-master (MEMBER)]      -> Khóa Dụng/Hỷ/Kỵ Thần -> Viết 02_Menh_Thu + 03_Tu_Vi_14_Cung (tách 3 tầng sao + Thiên Cơ Đạo) + 04_Bat_Tu + 05_Van_Han
             │
             ▼
[3. destiny-numerology-advisor (MEMBER)]     -> Luận giải 06/07_Than_So_Hoc (Pythagoras + Phillips 3x3) + 00_Huong_Dan + 00_Tong_Hop + Chuyên đề Gia đình / 7 Đại họa
             │
             ▼
[4. destiny-fengshui-iching-master (MEMBER)] -> Áp lưới 9 cung Dương Trạch 64 Cục + Đông y Thiên Kỷ -> 08_Phong_Thuy_Duong_Trach + 09_Y_Hoc_Duong_Sinh + 90 năm trọn đời + 100% PDF
             │
             ▼
[5. destiny-qa-auditor (READ-ONLY QA)]       -> Chạy qa_dossier_auditor.py (--strict-clean --require-90y --require-pdf) -> Soi ảnh/PDF mắt thật -> Scorecard iFixAi A-F
             │
             ▼  [CHỐT HỎI SAU KHI NGƯỜI DÙNG OK BỘ HỒ SƠ + PDF]
[6. TÙY CHỌN VIDEO TÓM TẮT 8–10 PHÚT 1080p] -> Hỏi người dùng có muốn làm Video không?
   • Ảnh: Gửi 1–3 ảnh thật (cắt sạch 0 biển số/PII) | Không có → tạo minh họa 3D/2D nghệ thuật (image-generator / auto-2d3d 0đ)
   • Giọng: Có ai33.pro → dùng ai33.pro | Không có → miễn phí edge-tts / gTTS (0đ)
   • Nhạc nền (15–20%, -14 LUFS): Có Suno/Flow Music → dùng file có sẵn | Không có → nhạc miễn phí / Ambient Ngũ Cung 0đ
   • QA Video bắt buộc: Exit code 0 (-14 LUFS, 0 gấp nhịp) + soi lưới ảnh 3×3 bằng read_file

[Luồng B — Gọi Độc Lập Phong Thủy Nhà Ở / Kinh Dịch 64 Quẻ / Tam Tài / Tiểu Lục Nhâm]
[destiny-fengshui-iching-master (MEMBER)]    -> Dùng skill phong-thuy-thien-ky-nghe-hai-ha (Hard Stop hướng nhà thật) -> Xuất báo cáo Dương Trạch / Kinh Dịch + PDF -> destiny-qa-auditor QA
```

## 2. Đường Dẫn Động Cơ & Tài Liệu Chuẩn (Dùng Chung Global Skill `tu-vi-bat-tu-than-so-hoc` — Chuẩn V3.0)
- **Động cơ tất định gốc:** `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\scripts\destiny_pipeline.py`
- **Chụp ảnh minh chứng 14 cung mũi tên:** `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\scripts\generate_palace_screenshots.py`
- **Động cơ Trọn Đời 90 Năm (9 thập kỷ · 90 tệp năm × 12 tháng):** `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\scripts\lifetime_90y_engine.py`
- **Xuất PDF A4 đa tiến trình (100% MD → PDF):** `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\scripts\export_dossier_pdf.py`
- **Kiểm toán 18 bước V3.1 (90 năm + PDF + 24 Tiết Khí + Trùng sao + Gia đình):** `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\scripts\qa_dossier_auditor.py`
- **Dựng Video Tóm Tắt `8–10p` `1080p` Thích Ứng Free/Pro (V3.2):** `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\scripts\destiny_video_pipeline.py`
- **JSON mẫu ẩn danh:** `C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\examples\sample_profiles.json`
- **Sub-skill chuyên biệt Phong Thủy & Kinh Dịch:** `C:\Users\INFOASIA\.gemini\config\plugins\team-tu-vi-bat-tu-than-so-hoc\skills\phong-thuy-thien-ky-nghe-hai-ha\SKILL.md`
- **9 Tài liệu học thuật & SOP V3.2 (`references/`):**
  1. `01-sop-v3-kien-truc-10-file-va-quy-tac-bat-bien.md` (kiến trúc 10 tệp `00..09`, phân tầng Người lớn vs Trẻ nhỏ)
  2. `02-chuyen-de-7-dai-hoa-sinh-mang-va-hon-phoi-can-tu.md` (7 đại họa, bộ sao cứu giải, Hôn phối, Kim Lâu/Hoang Ốc/Tam Tai, Căn tu)
  3. `03-thuat-toan-than-so-hoc-song-he-va-api.md` (18 chỉ số Pythagoras + Phillips 3x3 & 8 Mũi tên)
  4. `04-co-thu-tu-vi-bat-tu-va-quy-chuan-trich-dan.md` (Dụng Thần Điều Hậu/Phù Ức/Thông Quan & nguồn Cổ thư 3 tầng)
  5. `05-nghe-hai-ha-thien-co-dao-tu-vi-thuc-chien.md` (Pháp luận Tử Vi 9 bước Thiên Kỷ, 14 chính tinh, Tứ Hóa, 14 cách cục, 12 cung ↔ tạng phủ Đông y & diện tướng)
  6. `06-nghe-hai-ha-dia-mach-dao-duong-trach-phong-thuy.md` (Hậu Thiên Bát Quái 8 phương vị, 64 Cục Dương Trạch, phòng ngủ–bếp–WC–phòng khách & hóa giải 1/3 hung vận)
  7. `07-nghe-hai-ha-nhan-gian-dao-kinh-dich-64-que.md` (Bảng tra đủ 64 Quẻ Kinh Dịch xử thế, khung Tam Tài + 6 Thời Vị & Tiểu Lục Nhâm)
  8. `08-danh-muc-trich-dan-co-thu-va-toa-do-chuong-muc.md` (Bảng tra Quyển/Chương/Mục chuẩn chống bịa số trang ảo & chuẩn ảnh minh chứng)
  9. `09-quy-trinh-video-tom-tat-menh-ly-va-fallback-mien-phi.md` (Luôn xuất Full + `100%` PDF → Hỏi làm Video `8–10p`, tự fallback ảnh 3D/2D, giọng miễn phí `edge-tts` & nhạc nền miễn phí Ambient Ngũ Cung `-14 LUFS`)

## 3. Lệnh Chạy Nhanh Chuẩn V3.2 (Python313 — `Exit code 0`)
```powershell
$PY = "C:\Users\INFOASIA\AppData\Local\Programs\Python\Python313\python.exe"
$SK = "C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\scripts"

# 1. Lập hồ sơ gốc + Bảng Sự Thật Gia Đình + Tinh Bàn HTML:
& $PY "$SK\destiny_pipeline.py" --input "<profiles.json>" --output-dir "<thu_muc_xuat>" --target-year 2027 --years 20 --group-by-member

# 2. Chụp 16 ảnh tinh bàn & mũi tên đỏ chỉ từng cung:
& $PY "$SK\generate_palace_screenshots.py" --dossier-dir "<thu_muc_xuat>"

# 3. Sinh trọn đời 90 năm từ năm sinh (9 thập kỷ · 90 tệp năm × 12 tháng + Ground Truth JSON):
& $PY "$SK\lifetime_90y_engine.py" --dossier-dir "<thu_muc_xuat>" --current-year 2027 --span-years 90

# 4. Xuất PDF A4 cho 100% tệp Markdown (lõi + cuốn Trọn Bộ + 90 năm):
& $PY "$SK\export_dossier_pdf.py" --dossier-dir "<thu_muc_xuat>" --workers 4

# 5. Kiểm toán độc lập V3.1 (0 trùng sao + chéo gia đình + 90 năm + 100% MD->PDF + strict-clean):
& $PY "$SK\qa_dossier_auditor.py" --dossier-dir "<thu_muc_xuat>" --facts-dir "<thu_muc_xuat>" --strict-clean --require-90y --require-pdf

# 6. (SAU KHI NGƯỜI DÙNG OK BỘ PDF & ĐỒNG Ý LÀM VIDEO) Kiểm tra máy & dựng Video 8-10p 1080p:
& $PY "$SK\destiny_video_pipeline.py" --check-env
& $PY "$SK\destiny_video_pipeline.py" --script "<script_video.json>" --dossier-dir "<thu_muc_xuat>" --photos "<thu_muc_anh_hoac_bo_trong>" --tts auto --bgm auto --output "<video_1080p.mp4>"
```

## 4. Bộ Sản Phẩm Mẫu, Bộ Nhớ Dài Hạn & Bảo Mật Dữ Liệu Riêng Tư
- **Bộ Mẫu Trình Diễn PDF + Video `1080p` (Nhân vật AI 100%, gồm ca Thuận Vận & ca Phạm Hạn Hóa Giải 4 Lớp):** [BO_MAU_PDF_VA_VIDEO_V32 trên GitHub](https://github.com/thanhdientech/kit-tu-vi-bat-tu-than-so-hoc-antigravity/tree/main/BO_MAU_PDF_VA_VIDEO_V32)
- **Bộ nhớ Team dùng chung:** `C:\Users\INFOASIA\.gemini\config\team_memory\teams\team-tu-vi-bat-tu-than-so-hoc\MEMORY.md`
- **Lưu ý riêng tư:** Chỉ lưu tên/ngày sinh/lá số thật của người dùng trong thư mục xuất riêng của dự án cục bộ, tuyệt đối không ghi vào `plugins/` hay đẩy lên Git Public.
