---
name: tu-vi-bat-tu-than-so-hoc
description: "Luận giải Tử Vi (iztro-py), Bát Tự 24 Tiết Khí, Thần Số Học & Thiên Kỷ: xuất full 90 năm, 100% PDF & video 1080p Free/Pro."
group: "Huyền Học & Khai Vấn"
---

# Hệ Thống Luận Giải Toàn Diện Tử Vi Đẩu Số • Bát Tự 24 Tiết Khí • Thần Số Học • Phong Thủy & Kinh Dịch Thiên Kỷ (`SOP V3.2`)

<!-- JAVIS_TRIGGER_ARCHIVE_START -->
## Khi nào dùng (Triggers & Ngữ cảnh kích hoạt đầy đủ)

> Kích hoạt khi người dùng yêu cầu lập lá số và luận giải Tử Vi Đẩu Số (12 cung, 14 chính tinh, Tứ Hóa, Lai Nhân Cung, Đại Vận, Tiểu Hạn, pháp luận Thiên Cơ Đạo Nghê Hải Hạ), lập Tứ Trụ Bát Tự Tử Bình chuẩn 24 Tiết Khí (Nhật Chủ, Dụng Thần, Hỷ Thần, Kỵ Thần, Thập Thần, Nạp Âm 60 Hoa Giáp), tính Thần Số Học Pythagoras / Nhân Số Học (Đường Đời, Sứ Mệnh, Linh Hồn, Nhân Cách, 4 Đỉnh Kim Tự Tháp, Biểu Đồ Ngày Sinh 3x3 & Mũi Tên), xem Phong Thủy Dương Trạch 64 Cục theo Hậu Thiên Bát Quái (Địa Mạch Đạo — Nghê Hải Hạ: phòng ngủ, bếp, phòng khách, WC, hóa giải 1/3 hung vận Tử Vi), tra Kinh Dịch 64 Quẻ (Nhân Gian Đạo), phân tích Tam Tài / Tiểu Lục Nhâm, thẩm định 7 Đại Họa Sinh Mạng, xem tuổi Hôn Phối / Bạn Làm Ăn / Kim Lâu / Hoang Ốc / Tam Tai / Căn Tu Tâm Linh, hoặc xuất trọn bộ Hồ sơ Mệnh Thư SOP V3.0 kèm bản đồ Tinh bàn HTML 12 cung tương tác.
> TRIGGERS: "tử vi", "tu vi", "tử vi đẩu số", "tu vi dau so", "lá số tử vi", "la so tu vi", "bát tự", "bat tu", "tứ trụ", "tu tru", "tử bình", "tu binh", "dụng thần", "dung than", "thần số học", "than so hoc", "nhân số học", "nhan so hoc", "pythagoras", "numerology", "iztro", "mệnh thư", "menh thu", "lai nhân cung", "kim tự tháp thần số học", "kim lâu", "hoang ốc", "tam tai", "hôn phối", "căn tu", "7 đại họa", "nghê hải hạ", "nghe hai ha", "ni haixia", "thiên kỷ", "thien ky", "dương trạch", "duong trach", "phong thủy nhà ở", "phong thuy", "64 cục dương trạch", "kinh dịch 64 quẻ", "kinh dich", "tiểu lục nhâm", "địa mạch đạo", "thiên cơ đạo", "nhân gian đạo".
<!-- JAVIS_TRIGGER_ARCHIVE_END -->

- **Nguồn gốc / Kho Git Upstream:** [Sylar-Long/iztro-py (Thiên Văn Bát Tự & Tử Vi)](https://github.com/Sylar-Long/iztro-py) · [jonhnsonzz/nihaisha-tianji (Thiên Kỷ — MIT)](https://github.com/jonhnsonzz/nihaisha-tianji) · [Renhuai123/ziwei-doushu (Tử Vi Thiên Kỷ — MIT/CC BY 4.0)](https://github.com/Renhuai123/ziwei-doushu) · [zenoyang-ai/nihaixia-tianji-skill (Tam Tài & Tiểu Lục Nhâm — MIT)](https://github.com/zenoyang-ai/nihaixia-tianji-skill)

## 1. Thiết Luật Chống Ảo Giác Ngành #11 (`GEMINI.md` — Cấm Tự Nhẩm Bằng LLM)

1. **Cấm tự đổi lịch Dương $\leftrightarrow$ Âm, cấm tự nhẩm Can Chi / Cục số / An sao / Cộng số bằng LLM:** Bắt buộc chạy động cơ tất định [`scripts/destiny_pipeline.py`](./scripts/destiny_pipeline.py) trước khi viết bất kỳ dòng luận giải nào.
2. **Kiểm tra đủ Dữ kiện Đầu vào Cứng (`Hard Stop Chốt 1B`):** Phải có đủ **Họ tên khai sinh có dấu**, **Giới tính**, **Ngày-Tháng-Năm sinh Dương lịch**, và **Giờ-Phút sinh** (nếu thiếu giờ sinh thì chỉ được tính Thần Số Học & 3 trụ Năm-Tháng-Ngày của Bát Tự, tuyệt đối không bịa giờ sinh để an lá số Tử Vi).
3. **Tách bạch 3 Tầng Sao Tử Vi:** Dựa trên bảng trích xuất của `destiny_pipeline.py`, phân biệt rạch ròi **Sao Tọa Thủ** vs. **Sao Xung Chiếu / Tam Hợp Hội Chiếu** vs. **Sao Giáp Cung**; nghiêm cấm viết gộp sao chiếu vào chung ngoặc đơn với sao tọa thủ.
4. **Cắt Trụ Tháng Bát Tự theo 24 Tiết Khí:** Luôn lấy Trụ Tháng từ động cơ `lunar_python` (cắt theo giờ giao Tiết khí chính xác đến từng giây), không bao giờ lấy theo ngày mùng 1 Âm lịch.

---

## 2. Bảng Điều Phối Công Cụ CLI & Kho Tri Thức (`scripts/` & `references/`)

| Hạng Mục Thực Thi | Tệp Công Cụ / Tham Chiếu | Chức Năng Cốt Lõi |
| :--- | :--- | :--- |
| **Động cơ An Sao, Bát Tự & Thần Số Học** | [`scripts/destiny_pipeline.py`](./scripts/destiny_pipeline.py) | Chạy Offline (`iztro-py` `vi-VN` + `lunar_python` 24 Tiết Khí + Pythagoras/Phillips): xuất `01_Ho_So_Goc_*_TOOL.md`, `Ban_Do_La_So_*_TOOL.html`, `facts_*.json` & `family_facts_master.json`. |
| **Chụp Ảnh Minh Chứng 14 Cung Mũi Tên** | [`scripts/generate_palace_screenshots.py`](./scripts/generate_palace_screenshots.py) | Chụp 16 ảnh PNG sắc nét/người (`00_Tinh_Ban_Bac_Phai_iztro.png`, lá số Nam phái, và 14 ảnh mũi tên đỏ chỉ từng cung + tia Tam Phương Tứ Chính). |
| **Động Cơ Lưu Niên Trọn Đời 90 Năm (V3.1)** | [`scripts/lifetime_90y_engine.py`](./scripts/lifetime_90y_engine.py) | Sinh `lifetime_90y_*.json` + 9 thập kỷ (`90` tệp năm × 12 tháng = `1.080` tháng/người), khóa đủ **12/12 cung Lưu Nguyệt/năm** (0 nhảy cóc), ẩn Kim Lâu/Hoang Ốc cho tuổi `≤ 17`, đồng bộ Đồng Hạn `1–5t` & ảnh mũi tên cung Lưu Thái Tuế. |
| **Xuất PDF 100% Tệp Markdown (V3.1)** | [`scripts/export_dossier_pdf.py`](./scripts/export_dossier_pdf.py) | Xuất PDF A4 đa tiến trình cho **100% tệp `.md`** với tiêu đề H1 tiếng Việt sạch + chân trang thống nhất `QA V3.1` (Gia đình, 10 tệp lõi, cuốn Trọn Bộ, 90 tệp năm + 9 thập kỷ + mục lục 90 năm). |
| **Trình Kiểm Toán Độc Lập 18 Bước (V3.1)** | [`scripts/qa_dossier_auditor.py`](./scripts/qa_dossier_auditor.py) | Đối chiếu tự động 100% tệp lõi + File `05` (Can Chi 24 Tiết Khí ngày 15 DL) + 90 năm (`12/12` Lưu Nguyệt/năm, ẩn hạn `≤ 17t`), quét trùng sao, GFM table, 100% MD↔PDF bằng `fitz` & `--strict-clean`. |
| **Dựng Video Tóm Tắt `8–10p` Free/Pro (V3.2)** | [`scripts/destiny_video_pipeline.py`](./scripts/destiny_video_pipeline.py) | Tự động nhận diện máy (`--check-env`): ảnh thật hoặc 3D/2D nghệ thuật, giọng `ai33.pro` hoặc miễn phí `edge-tts`, nhạc `Suno/Flow` hoặc miễn phí Ambient Ngũ Cung `-14 LUFS`, xuất MP4 `1080p` + `.srt` + QA `3×3`. |
| **SOP Video Mệnh Lý & Fallback Miễn Phí** | [`references/09-quy-trinh-video-tom-tat-menh-ly-va-fallback-mien-phi.md`](./references/09-quy-trinh-video-tom-tat-menh-ly-va-fallback-mien-phi.md) | Quy trình 2 chặng (Luôn xuất Full + `100%` PDF → Hỏi người dùng làm video sau khi OK), kịch bản 9 chương Micro-Beat, bố cục Cinema 3 vùng `0` đè chữ & cổng QA 4 Nguyên Tắc Vàng. |
| **Danh Mục Trích Dẫn Cổ Thư & Chương Mục** | [`references/08-danh-muc-trich-dan-co-thu-va-toa-do-chuong-muc.md`](./references/08-danh-muc-trich-dan-co-thu-va-toa-do-chuong-muc.md) | Bảng tra tọa độ Quyển/Chương/Mục chuẩn xác cho 12 nhóm luận giải (cấm bịa số trang ảo) & quy chuẩn nhúng ảnh minh chứng. |
| **Mẫu Dữ Liệu Đầu Vào Chuẩn JSON** | [`examples/sample_profiles.json`](./examples/sample_profiles.json) | Khung JSON mẫu ẩn danh cho chế độ chạy 1 người hoặc chạy hàng loạt cho cả gia đình / đội nhóm. |
| **SOP V3.0: Kiến Trúc 10 File & Quy Tắc** | [`references/01-sop-v3-kien-truc-10-file-va-quy-tac-bat-bien.md`](./references/01-sop-v3-kien-truc-10-file-va-quy-tac-bat-bien.md) | 6 nguyên tắc bất biến, cấu trúc chi tiết 10 tệp hồ sơ cá nhân (`00`..`09`), phân tầng Người lớn vs Trẻ nhỏ & mẫu Prompt chuyên sâu. |
| **Chuyên Đề 7 Đại Họa, Hôn Phối & Căn Tu** | [`references/02-chuyen-de-7-dai-hoa-sinh-mang-va-hon-phoi-can-tu.md`](./references/02-chuyen-de-7-dai-hoa-sinh-mang-va-hon-phoi-can-tu.md) | Ma trận thẩm định 7 đại họa sinh mạng + Bộ sao cứu giải; Hôn phối, Bạn làm ăn, Kim Lâu/Hoang Ốc/Tam Tai & Thẩm tra Căn tu tâm linh. |
| **Thuật Toán Thần Số Học Song Hệ & API** | [`references/03-thuat-toan-than-so-hoc-song-he-va-api.md`](./references/03-thuat-toan-than-so-hoc-song-he-va-api.md) | Công thức 18 chỉ số Pythagoras Quốc Tế (`Goodwin/Decoz`), quy tắc tách chữ `Y`, Nhân Số Học (`Phillips` 3x3 & 8 Mũi tên) & tham chiếu đa hệ API. |
| **Cổ Thư Tử Vi – Bát Tự & Trích Dẫn Cấp 1** | [`references/04-co-thu-tu-vi-bat-tu-va-quy-chuan-trich-dan.md`](./references/04-co-thu-tu-vi-bat-tu-va-quy-chuan-trich-dan.md) | Phương pháp định Dụng Thần (Điều Hậu / Phù Ức / Thông Quan), danh mục Cổ thư chuẩn Chốt 2 & quy tắc trình bày nguồn 3 tầng. |
| **Thiên Cơ Đạo — Tử Vi Thực Chiến Nghê Hải Hạ** | [`references/05-nghe-hai-ha-thien-co-dao-tu-vi-thuc-chien.md`](./references/05-nghe-hai-ha-thien-co-dao-tu-vi-thuc-chien.md) | Pháp luận 9 bước Tam Hợp phái Thiên Kỷ, 14 chính tinh, Tứ Hóa, 14 cách cục, liên kết 12 cung ↔ tạng phủ Đông y & Ngũ Hình diện tướng. |
| **Địa Mạch Đạo — Dương Trạch Phong Thủy 64 Cục** | [`references/06-nghe-hai-ha-dia-mach-dao-duong-trach-phong-thuy.md`](./references/06-nghe-hai-ha-dia-mach-dao-duong-trach-phong-thuy.md) | Hậu Thiên Bát Quái 8 phương vị gia đình, 64 Cục Dương Trạch, vị trí phòng ngủ–bếp–WC–phòng khách & phép hóa giải 1/3 hung vận Tử Vi. |
| **Nhân Gian Đạo — Kinh Dịch 64 Quẻ & Tiểu Lục Nhâm** | [`references/07-nghe-hai-ha-nhan-gian-dao-kinh-dich-64-que.md`](./references/07-nghe-hai-ha-nhan-gian-dao-kinh-dich-64-que.md) | Bảng tra đủ 64 Quẻ Kinh Dịch xử thế, khung phân tích quyết định Tam Tài (Thiên–Địa–Nhân) + 6 Thời Vị Quẻ Càn & Tiểu Lục Nhâm. |

---

## 3. Quy Trình Thực Thi Chuẩn 4 Bước Cuốn Chiếu (`First-Time Right`)

### Bước 1 — Chạy Động Cơ Lập Hồ Sơ Kỹ Thuật Gốc & Tinh Bàn HTML (`Exit code 0`)
- **Chạy cho 1 cá nhân:**
  ```powershell
  python "$HOME/.gemini/config/skills/tu-vi-bat-tu-than-so-hoc/scripts/destiny_pipeline.py" --name "Nguyễn Văn An" --dob 1990-08-15 --time 10:30 --gender Nam --birthplace "TP. Hồ Chí Minh" --output-dir "<thu_muc_xuat>" --target-year 2026
  ```
- **Chạy cho cả gia đình / nhiều thành viên (tách thư mục con chuẩn SOP V3.0):**
  ```powershell
  python "$HOME/.gemini/config/skills/tu-vi-bat-tu-than-so-hoc/scripts/destiny_pipeline.py" --input "<profiles.json>" --output-dir "<thu_muc_xuat>" --target-year 2026 --group-by-member
  ```

### Bước 2 — Khóa Facts & Định Dụng Thần Bát Tự
- Đọc tệp `01_Ho_So_Goc_<Slug>_TOOL.md` và `facts_<Slug>.json` vừa xuất làm **Nguồn Sự Thật Duy Nhất (Single Source of Truth)**.
- Xác định cường nhược Nhật Chủ theo Lệnh Tháng (Tiết khí) để chốt **Dụng Thần — Hỷ Thần — Kỵ Thần** theo hướng dẫn tại [`references/04-co-thu-tu-vi-bat-tu-va-quy-chuan-trich-dan.md`](./references/04-co-thu-tu-vi-bat-tu-va-quy-chuan-trich-dan.md).

### Bước 3 — Biên Soạn Luận Giải Cuốn Chiếu Theo SOP V3.0
- Nếu người dùng hỏi nhanh / xem lá số tóm tắt: Xuất bảng Tinh bàn + Tứ Trụ + Thần Số Học kèm luận giải cốt lõi và tọa độ Cổ thư.
- Nếu người dùng yêu cầu **Hồ sơ Toàn diện SOP V3.0**: Viết cuốn chiếu từng thành viên đủ **10 tệp `.md`** (`00`..`09`) theo đặc tả tại [`references/01-sop-v3-kien-truc-10-file-va-quy-tac-bat-bien.md`](./references/01-sop-v3-kien-truc-10-file-va-quy-tac-bat-bien.md) + **2 tệp Chuyên đề Trung tâm** (nếu làm cho gia đình) theo [`references/02-chuyen-de-7-dai-hoa-sinh-mang-va-hon-phoi-can-tu.md`](./references/02-chuyen-de-7-dai-hoa-sinh-mang-va-hon-phoi-can-tu.md).

### Bước 4 — Sinh Ảnh Minh Chứng 14 Cung, Trọn Đời 90 Năm & Xuất 100% PDF (`V3.0`)
```powershell
$PY = "C:\Users\INFOASIA\AppData\Local\Programs\Python\Python313\python.exe"
$SK = "C:\Users\INFOASIA\.gemini\config\skills\tu-vi-bat-tu-than-so-hoc\scripts"
& $PY "$SK\generate_palace_screenshots.py" --dossier-dir "<thu_muc_xuat>"
& $PY "$SK\lifetime_90y_engine.py" --dossier-dir "<thu_muc_xuat>" --current-year 2026 --span-years 90
& $PY "$SK\export_dossier_pdf.py" --dossier-dir "<thu_muc_xuat>" --workers 4
```

### Bước 5 — Kiểm Toán Độc Lập V3.2 (`Exit code 0` + Soi Mắt Thật PDF/Ảnh)
- Chạy trình kiểm toán độc lập xác minh `0` lỗi số liệu, `0` trùng sao, đủ `90/90` năm × `12` tháng, đủ `100%` MD↔PDF và sạch bản xuất bản:
  ```powershell
  & $PY "$SK\qa_dossier_auditor.py" --dossier-dir "<thu_muc_xuat>" --facts-dir "<thu_muc_xuat>" --strict-clean --require-90y --require-pdf
  ```

### Bước 6 — Hỏi Người Dùng Làm Video Tóm Tắt `8–10 Phút` (`1080p`) Sau Khi OK Bộ PDF (`V3.2`)
- **Luôn bàn giao trọn bộ Hồ sơ FULL + `100%` PDF trước**; ngay khi người dùng xác nhận **OK**, chủ động hỏi có muốn dựng thêm **Video tóm tắt `8–10 phút` (`1080p` + `.srt`)** không (xem chi tiết tại [`references/09-quy-trinh-video-tom-tat-menh-ly-va-fallback-mien-phi.md`](./references/09-quy-trinh-video-tom-tat-menh-ly-va-fallback-mien-phi.md)).
- Nếu người dùng đồng ý:
  1. Hỏi xin **1–3 ảnh thật** (nếu không có → tự tạo minh họa **3D/2D nghệ thuật** hợp Dụng Thần hoặc bật `auto-2d3d`).
  2. Chạy kiểm tra tài nguyên máy (`--check-env`) để tự chọn tầng **Pro (`ai33.pro` / `Suno` / `Flow Music`)** hoặc **Miễn phí `0đ` (`edge-tts` / `free-ambient`)**:
     ```powershell
     python "<skill_dir>/scripts/destiny_video_pipeline.py" --check-env
     python "<skill_dir>/scripts/destiny_video_pipeline.py" --script "<script_video.json>" --dossier-dir "<thu_muc_xuat>" --photos "<thu_muc_anh_hoac_bo_trong>" --tts auto --bgm auto --output "<video_1080p.mp4>"
     ```
  3. Kiểm định QA (`Exit code 0`, `-14.0 ± 0.6 LUFS`) và mở soi trực tiếp lưới ảnh `3×3` bằng `read_file` (`0` đè chữ, `0` che tinh bàn, `0` lộ biển số/PII) trước khi bàn giao.
