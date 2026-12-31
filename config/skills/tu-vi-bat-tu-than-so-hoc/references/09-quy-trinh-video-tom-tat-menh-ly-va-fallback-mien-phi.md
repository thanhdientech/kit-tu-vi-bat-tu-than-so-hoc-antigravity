# Quy Trình Dựng Video Tóm Tắt Mệnh Lý `8–10 Phút` (`1080p`) & Cơ Chế Tự Thích Ứng Tài Nguyên (`Free 0đ` ↔ `Pro`) — Chuẩn SOP V3.2

> Tài liệu vận hành chính thức cho **Team 16 (`team-tu-vi-bat-tu-than-so-hoc`)** và Skill **`tu-vi-bat-tu-than-so-hoc`**.
> Mục tiêu: Mọi lần xem Tử Vi – Bát Tự – Thần Số Học đều **luôn xuất trọn bộ hồ sơ FULL + `100%` PDF trước**; ngay khi người dùng xác nhận **OK**, Agent chủ động hỏi có muốn dựng thêm **Video tóm tắt `8–10 phút` (`1080p` + `.srt`)** dễ xem/gửi tặng người thân hay không, và tự động chạy trơn tru trên **mọi máy tính** (có hay không có ảnh thật, có hay không có API trả phí `ai33.pro` / nhạc `Suno`).

---

## 1. Luồng Giao Tiếp 2 Chặng Bắt Buộc (`Always-Full PDF First → Post-OK Video Offer`)

1. **Chặng 1 — Luôn Xuất Kết Quả FULL + `100%` PDF (`Zero-Shortcut Lock`):**
   - Dù xem cho **1 cá nhân** hay **cả gia đình**, hệ thống mặc định triển khai đủ trọn gói SOP V3.2:
     - `facts_*.json` + `01_Ho_So_Goc_*_TOOL.md` + Tinh bàn HTML tương tác 12 cung.
     - `15–16` ảnh tinh bàn có **mũi tên đỏ** chỉ từng cung (`generate_palace_screenshots.py`).
     - Trọn bộ `10` tệp cốt lõi `00`–`09` (có đủ 3 khối `Dẫn chứng Cổ thư · Kết luận · Tư vấn phải làm gì`, tách 3 tầng sao, khóa 1 hệ phái chống trùng sao).
     - Lưu niên trọn đời **90 năm** chia 9 thập kỷ (`lifetime_90y_engine.py`, `12/12` Lưu Nguyệt/năm).
     - **Xuất `100%` tệp `.md` → `.pdf` A4** (bao gồm cuốn **Trọn Bộ PDF** có bìa & mục lục, `export_dossier_pdf.py`).
     - Kiểm toán độc lập `qa_dossier_auditor.py --strict-clean --require-90y --require-pdf` đạt **`Exit code 0`** + soi mắt thật trang PDF mẫu bằng `read_file`.
2. **Chặng 2 — Hỏi Sau Khi Người Dùng Xác Nhận OK (`Post-Dossier Video Offer Gate`):**
   - Không tự ý render video khi người dùng chưa xác nhận (tránh tốn thời gian/tín dụng).
   - Ngay khi bàn giao bộ hồ sơ & PDF (hoặc ngay khi người dùng phản hồi OK), **chủ động hỏi theo đúng mẫu**:
     > *"Anh/chị xem qua bộ hồ sơ & sách PDF trọn bộ thấy ổn chưa ạ? Nếu muốn nghe và xem nhanh trực quan (hoặc gửi tặng người thân), anh/chị có muốn em dựng thêm một **Video tóm tắt 8–10 phút Full HD (`1080p`, có tinh bàn mũi tên đỏ, phụ đề & nhạc nền)** không? Nếu có:*
     > *1. Anh/chị có **1–3 ảnh chân dung thật** của người được xem không (gửi trực tiếp ảnh hoặc link)? Nếu không có ảnh thật, em sẽ tự tạo **ảnh minh họa 3D/2D nghệ thuật** hợp Ngũ Hành Dụng Thần.*
     > *2. Giọng đọc & nhạc nền sẽ tự động ưu tiên công cụ sẵn có trên máy (Pro: `ai33.pro` / `Suno` / `Flow Music`), nếu máy chưa cài sẽ tự dùng **giọng đọc & nhạc nền miễn phí `0đ`** hoàn toàn sạch bản quyền!"*

---

## 2. Ma Trận Tự Thích Ứng Tài Nguyên Theo Máy Người Dùng (`Adaptive Tiers`)

Trước khi dựng video, chạy `destiny_video_pipeline.py --check-env` để tự nhận diện tài nguyên sẵn có trên máy và chọn đúng tầng tối ưu:

| Hạng Mục | Tầng Pro (Khi Máy Có Sẵn Tài Khoản / File) | Tầng Miễn Phí `0đ` (Tự Động Fallback — Chạy Mọi Máy) | Quy Chuẩn Bắt Buộc |
| :--- | :--- | :--- | :--- |
| **1. Hình ảnh nhân vật** | Người dùng gửi 1–3 ảnh thật (`.jpg`/`.png`) → tự xoay đúng chiều (`exif_transpose`), cắt khung chân dung sạch sẽ. | **Không có ảnh thật:** Dùng công cụ sinh ảnh AI (`image-generator`) vẽ 2–3 tranh minh họa **3D hoặc 2D nghệ thuật Á Đông** đúng Ngũ Hành Dụng Thần (`0` chữ AI rác); hoặc dùng chế độ **`auto-2d3d`** tích hợp sẵn trong `destiny_video_pipeline.py` (đồ họa huy hiệu/minh họa 2D–3D HTML/SVG ánh sáng nổi, chạy `0đ` offline). | Soi mắt thật bằng `read_file`: **`0` biển số xe, `0` thông tin cá nhân/nhạy cảm, `0` chi tiết phản cảm, `0` chữ AI rác**. |
| **2. Hình ảnh mệnh lý** | Chèn trực tiếp **7–8 ảnh tinh bàn Tử Vi mũi tên đỏ** thật từ `assets/` + 14–16 bảng infographic Tứ Trụ, Ngũ Hành, Thần Số Học 3×3, 4 Đỉnh, Lịch 4 Quý, Checklist 5 việc làm ngay. | Giữ nguyên 100% (tự render cục bộ bằng Playwright Chromium `0đ`, độ phân giải siêu nét `2400×990`). | Áp dụng chuyển động mượt **Ken Burns ±4.5%** lên khung hình tĩnh — **không dùng hoạt hình rối mắt hay MC ảo méo miệng**. |
| **3. Giọng đọc tiếng Việt** | Máy có API Key **`ai33.pro`** (`AI33_API_KEY` / `ELEVENLABS_API_KEY`) → ưu tiên `eleven_v3` giọng truyền cảm (`tung-dang` / `linh-nguyen`). | Máy **không có `ai33.pro`** → tự động chuyển sang **`edge-tts` miễn phí `0đ`** (`vi-VN-NamMinhNeural` hoặc `vi-VN-HoaiMyNeural`, không cần API key); nếu thiếu mạng/lỗi tự fallback sang **`gTTS`**. | Tách trường `display` (số ngắn gọn `14/04/1993`, `2027`) vs `voice` (viết ra chữ mượt để TTS không đọc vấp). |
| **4. Nhạc nền (`15%–20%`)** | Máy có sẵn file nhạc **Suno AI**, **Google Flow Music** hoặc file nhạc người dùng cung cấp (`--bgm <file.wav|mp3>`). | Máy **không có nhạc sẵn / Suno** → tự tìm file nhạc miễn phí trong thư mục assets hoặc kích hoạt bộ **tổng hợp nhạc nền Ngũ Cung Thiền / Ambient Lo-Fi 48kHz Stereo (`--bgm free-ambient`, `0đ`, `100%` sạch bản quyền, chạy offline bằng NumPy/SciPy)**. | Bắt buộc normalize BGM về **`-14.0 LUFS`** trước rồi mới trộn ở mức **`15%–20%`** (nền khoảng nghỉ **`-32.5..-21.5 dBFS`**, đều cả 4 quý `Q1..Q4`). |
| **5. Mã hóa Video MP4** | Tự kiểm tra GPU **`h264_nvenc`** nếu driver hỗ trợ. | Tự động fallback sang **`libx264 -preset fast -crf 20`** (`yuv420p`, `30 fps`, `faststart`). | Chạy mượt trên mọi máy Windows/macOS/Linux có `FFmpeg`. |

---

## 3. Kiến Trúc Kịch Bản 9 Chương (`8–10 Phút` · ~`1.850–2.100` Từ) & Bố Cục Cinema 3 Vùng

### 3.1. Bố Cục `1920×1080` Cách Ly Tuyệt Đối (`0%` Đè Chữ / `0%` Che Tinh Bàn)
- **Vùng 1 — Thanh Tiêu Đề Chương cố định (`y = 0..84px`):** Nền xanh đêm viền vàng kim, hiển thị nhãn chương (`PHẦN 1 · BÁT TỰ & DỤNG THẦN`) và tiêu đề trọng tâm.
- **Vùng 2 — Khung Trình Chiếu Cinema Viewport (`y = 84..876px` · cao `792px`):** Toàn bộ ảnh chân dung thật / minh họa 3D-2D, tinh bàn mũi tên đỏ và bảng đồ họa chuyển động Ken Burns nhẹ `4.5%` kèm fade `0.35s` êm mắt.
- **Vùng 3 — Hộp Phụ Đề Đen Đặc cô lập (`y = 876..1080px` · cao `204px`):** Phụ đề tiếng Việt `.ASS` (Font `Segoe UI` cỡ `41`, chữ trắng viền đậm, tự chia 2 dòng cân đối) nằm **100% bên trong hộp riêng** — không bao giờ đè lên tinh bàn hay ảnh chân dung.

### 3.2. Cấu Trúc 9 Chương Chuẩn Mực (Đủ Tinh Hoa Bộ Hồ Sơ 100+ Trang Trong 9 Phút)
1. **Chương 0 — Mở đầu (`~35s`):** Lời chào ấm áp, ảnh chân dung thật (hoặc minh họa 2D/3D), thẻ căn cước mệnh lý khóa cứng & toàn cảnh tinh bàn 12 cung.
2. **Chương 1 — Bát Tự 24 Tiết Khí & Dụng Thần (`~55s`):** Tứ Trụ 4 cột, biểu đồ cân bằng Ngũ Hành 8 chữ, công thức vàng suốt đời (`Dụng Thần · Hỷ Thần · Kỵ Thần`).
3. **Chương 2 — Tử Vi & Cách Cục Mệnh – Quan – Tài – Điền (`~65s`):** 4 tinh bàn mũi tên đỏ (`Mệnh`, `Quan Lộc`, `Tài Bạch`, `Điền Trạch`) + 1 ảnh chân dung/minh họa.
4. **Chương 3 — Hậu Vận Cung Thân & Đại Vận Hiện Tại (`~45s`):** 2 tinh bàn mũi tên đỏ (`Cung Thân` & `Cung Đại Vận 10 năm`).
5. **Chương 4 — Thần Số Học Song Hệ (`~65s`):** 4 chỉ số lõi (`Đường Đời · Sứ Mệnh · Linh Hồn · Lý Trí/Cân Bằng`), Biểu đồ `3×3` Phillips (Mũi tên mạnh & trục trống), 4 Đỉnh Kim Tự Tháp & bài học Nợ Nghiệp.
6. **Chương 5 — Trọng Tâm Năm Mục Tiêu & Lộ Trình 20 Năm (`~125s`):** Tinh bàn mũi tên đỏ cung Lưu Thái Tuế + 4 tia Lưu Tứ Hóa, 2 cửa sáng & 2 chốt chặn, lịch 4 quý chuẩn 24 Tiết Khí, các mốc Đại Cát sạch hạn 20 năm tới.
7. **Chương 6 — Gia Đạo / Lai Nhân Cung / Tương Hợp Người Thân (`~50s`):** Tinh bàn mũi tên đỏ `Lai Nhân Cung` + bảng so sánh đối xứng với Vợ/Chồng/Anh em/Con cái (nếu có).
8. **Chương 7 — Dưỡng Sinh Đông Y Thiên Kỷ & 5 Thói Quen Làm Ngay (`~70s`):** 3 trọng điểm sức khỏe, ảnh chân dung/minh họa Dương Trạch (`2/3 > 1/3`) và Checklist 5 hành động thực tế mỗi ngày.
9. **Chương 8 — Lời Chúc & Cách Dùng Kèm Cuốn PDF (`~30s`):** Lời chúc ý nghĩa + hướng dẫn mở đúng trang tháng trong cuốn PDF trọn bộ & lịch 90 năm.

### 3.3. Nhịp Nghỉ Chuẩn Cảm Xúc (Cấm Đọc Dính Liền)
- Cuối câu bình thường: `pause_after = 0.50–0.55s`.
- Chuyển ý hoặc ngay trước câu có cụm chuyển tiếp (*"Chuyển sang..."*, *"Phần..."*, *"Bước..."*): bắt buộc **`pause_after >= 0.85s`**.
- Chuyển chương lớn (`CH0` → `CH8`): bắt buộc **`pause_after = 1.20s`** kèm SFX nhẹ (`whoosh` / `bell`).
- Tuyệt đối cấm dùng bộ lọc `silenceremove=stop_periods=-1` cắt mất nhịp thở tự nhiên.

---

## 4. Lệnh Chạy Tự Động Bằng `scripts/destiny_video_pipeline.py`

```powershell
# 1. Kiểm tra tự động máy đang có gì (ai33.pro / edge-tts / Suno BGM / FFmpeg / Playwright):
python "<skill_dir>/scripts/destiny_video_pipeline.py" --check-env

# 2. Dựng video tự động chọn tầng tốt nhất theo máy (Pro nếu có, tự fallback Free 0đ nếu không):
python "<skill_dir>/scripts/destiny_video_pipeline.py" `
  --script "<thu_muc_video>/script_video.json" `
  --dossier-dir "<thu_muc_ho_so>" `
  --photos "<thu_muc_anh_that_hoac_bo_trong_de_dung_2d3d>" `
  --tts auto `
  --bgm auto `
  --output "<thu_muc_video>/Ho_So_Menh_Ly_1080p.mp4"

# 3. Ép chạy chế độ 100% Miễn phí 0đ (không cần API key, không cần ảnh thật, không cần nhạc Suno):
python "<skill_dir>/scripts/destiny_video_pipeline.py" `
  --script "<thu_muc_video>/script_video.json" `
  --dossier-dir "<thu_muc_ho_so>" `
  --tts edge-tts `
  --bgm free-ambient `
  --output "<thu_muc_video>/Ho_So_Menh_Ly_Free_1080p.mp4"
```

---

## 5. Cổng Kiểm Định QA Video Bắt Buộc Trước Khi Bàn Giao (Hard-Fail Gate)

Mọi video thành phẩm bắt buộc vượt qua đủ 2 lớp kiểm chứng:
1. **Kiểm định kỹ thuật & âm thanh tự động (`Exit code 0`):**
   - `destiny_video_pipeline.py` tự động gọi `qa_4_pillars_video_gate.py` (nếu có sẵn trên máy) hoặc chạy bộ **Self-QA tích hợp** đo trực tiếp: `ffprobe` (`1920×1080`, `30fps`, `aac 48kHz stereo`), độ ồn chuẩn phát sóng **`-14.0 ± 0.6 LUFS`**, nền BGM cả 4 quý `Q1..Q4` nằm gọn trong **`[-32.5, -21.5] dBFS`**, `0` nhịp chuyển phần bị gấp `< 0.75s`, và xuất ảnh lưới **`qa_contact_sheet_3x3.jpg`**.
2. **Kiểm định mắt thật (`read_file`):**
   - Mở đọc trực tiếp `qa_contact_sheet_3x3.jpg` (và ảnh cắt chân dung nếu dùng ảnh thật) để xác nhận: **`0` đè chữ**, độ tương phản chữ `>= 4.5:1`, **`0` che tinh bàn/mũi tên đỏ**, **`0` lộ biển số xe/thông tin cá nhân/chữ AI rác** rồi mới bàn giao kèm Scorecard iFixAi!
