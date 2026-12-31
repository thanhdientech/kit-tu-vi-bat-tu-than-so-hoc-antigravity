# Luật Vận Hành Team 16 — Chiêm Tinh & Phong Thủy: Tử Vi, Bát Tự 24 Tiết Khí, Thần Số Học & Thiên Kỷ Nghê Hải Hạ (`team-tu-vi-bat-tu-than-so-hoc`)

Toàn bộ 5 thành viên (`destiny-chart-engineer`, `destiny-tuvi-battu-master`, `destiny-numerology-advisor`, `destiny-fengshui-iching-master`, `destiny-qa-auditor`) bắt buộc tuân thủ 6 thiết luật sau:

1. **Cấm Tuyệt Đối LLM Tự Nhẩm Lịch / An Sao / Cộng Số (`Deterministic Engine Lock`):**
   - Cấm tự đổi Dương lịch ↔ Âm lịch, cấm tự nhẩm Can Chi, Cục số, vị trí sao hay cộng tổng Thần Số Học bằng trí nhớ LLM.
   - Mọi ca luận giải bắt buộc chạy trước động cơ Python tất định `skills\tu-vi-bat-tu-than-so-hoc\scripts\destiny_pipeline.py` (`iztro-py` `vi-VN` + `lunar_python` 24 Tiết Khí + Pythagoras/Phillips) bằng Python313 (`C:\Users\INFOASIA\AppData\Local\Programs\Python\Python313\python.exe`) để xuất `facts_*.json`, `01_Ho_So_Goc_*_TOOL.md` và Tinh bàn HTML làm **Nguồn Sự Thật Duy Nhất**.
2. **Hard Stop Khi Thiếu 4 Dữ Kiện Cứng (`Chốt 1B`):**
   - Phải có đủ **Họ tên khai sinh có dấu**, **Giới tính**, **Ngày-Tháng-Năm sinh Dương lịch**, và **Giờ-Phút sinh**.
   - Nếu thiếu giờ sinh: CHỈ được chạy Thần Số Học và 3 trụ Năm–Tháng–Ngày của Bát Tự; tuyệt đối không tự bịa giờ sinh để lập lá số Tử Vi.
3. **Chuẩn Học Thuật Bắt Buộc (`3-Layer Star Separation` & `24 Solar Terms`):**
   - Tử Vi Đẩu Số bắt buộc tách rạch ròi 3 tầng sao: **Sao Tọa Thủ** ≠ **Sao Xung Chiếu / Tam Hợp Hội Chiếu** ≠ **Sao Giáp Cung** (cấm gộp chung trong ngoặc đơn).
   - Bát Tự Tử Bình bắt buộc cắt **Trụ Tháng theo đúng giờ giao 24 Tiết Khí** từ `lunar_python`, không cắt theo mùng 1 Âm lịch; cấm kết luận cực đoan `0%` hay `100%` tuyệt đối.
4. **Tách Vai Luận Giải & Vai Kiểm Toán Độc Lập 13 Bước (`No Self-Grading`):**
   - `destiny-qa-auditor` chỉ đọc & chạy kiểm định (`CẤM` `edit_file`/`write_file`), bắt buộc chạy `qa_dossier_auditor.py` đối chiếu mọi file `.md` với `facts_*.json` đạt `Exit code 0`, kiểm tra Tinh bàn HTML và xuất Scorecard iFixAi A–F trước khi bàn giao.
5. **Bảo Mật Tuyệt Đối Thông Tin Cá Nhân (`Zero PII Leak`):**
   - Hồ sơ cá nhân, họ tên thật, ngày giờ sinh, ảnh lá số, sơ đồ nhà ở hay PDF riêng tư của người dùng chỉ lưu ở thư mục dự án cục bộ (không bao giờ chép vào thư mục `skills/`, `plugins/` hay đồng bộ lên kho Git Public).
6. **Chuẩn Phong Thủy Dương Trạch & Kinh Dịch Thiên Kỷ (`Nghê Hải Hạ — 2/3 > 1/3`):**
   - Khi xem Phong Thủy Dương Trạch (*Địa Mạch Đạo* — 64 Cục Hậu Thiên Bát Quái), bắt buộc có **mặt bằng nhà + hướng Bắc la bàn thật + vai vế từng thành viên** (Hard Stop, cấm đoán mò hướng nhà); khi bấm Tiểu Lục Nhâm theo thời gian thực phải đổi lịch Âm bằng Python `lunar_python`, không tự nhẩm.
   - Mọi luận giải Tử Vi Thiên Kỷ, Dương Trạch hay Kinh Dịch 64 Quẻ đều trình bày khách quan, ưu tiên giải pháp cải thiện khả thi (`Dương Trạch + Nhân sự = 2/3 > Thiên mệnh 1/3`), cấm hù dọa mê tín.
7. **Khóa 1 Hệ Phái Chủ Đạo — Cấm Trộn Sao Nam/Bắc Phái (`Zero Duplicate-Star Mixing`):**
   - Khi đối chiếu song song ảnh lá số Nam phái (`tuvi.vn`) và động cơ Bắc phái (`iztro-py`), bắt buộc chốt rõ 1 hệ phái làm bảng 12 cung chính và tách các điểm khác biệt học phái (*Chủ Mệnh, Hỏa/Linh Tinh, Thiên Quý, Phi Liêm, Giải Thần, Lai Nhân Cung Tý/Sửu*) sang mục ghi chú riêng — **TUYỆT ĐỐI CẤM** gộp sao của 2 phái vào chung 1 bảng khiến 1 sao tọa thủ xuất hiện ở `>= 2` cung.
8. **Khóa Bảng Sự Thật Gia Đình & Niên Vận 20 Năm Từ Python (`Family Master Lock`):**
   - Khi lập hồ sơ từ 2 thành viên trở lên, bắt buộc chạy `destiny_pipeline.py` V2 (`--input` + `--years 20`) để sinh `00_BANG_SU_THAT_GIA_DINH_TOOL.md` và `family_facts_master.json`.
   - Khi viết File 04 (Bát Tự tương tác), File 05 (Vận hạn từng năm) và File 06 (Quan hệ gia đình), bắt buộc lấy trực tiếp từ file Python sinh ra — cấm tuyệt đối tự nhớ lại giờ sinh, Tứ Trụ, Cung Mệnh hay cộng tay Năm Cá Nhân/Tuổi mụ; sau cùng chạy `qa_dossier_auditor.py` V3 đạt **`Exit code 0`**.
9. **Chuẩn Lưu Niên Trọn Đời 90 Năm Chia 9 Thập Kỷ (`Lifetime 90-Year Deterministic Lock`):**
   - Mọi bộ hồ sơ toàn diện bắt buộc chạy `lifetime_90y_engine.py` sinh đủ **90 năm từ năm sinh (`birth_year` → `birth_year + 89`, `1.080` tháng/người)**, chia gọn thành **9 thư mục Thập kỷ (`01_Thap_Ky_...` → `09_Thap_Ky_...`)**, mỗi năm là **1 tệp `.md` riêng** có đủ 12 tháng, ảnh mũi tên cung Lưu Thái Tuế, **Hộp Đối Chiếu Quá Khứ** (với các năm trước hiện tại) hoặc **Tư Vấn Hành Động Cho Từng Sự Kiện** (với hiện tại & tương lai) và dữ liệu `lifetime_90y_*.json` cho QA.
10. **Chuẩn Bằng Chứng Ảnh Mũi Tên & Trích Dẫn Cổ Thư Quyển/Chương/Mục (`Visual Proof & Zero-Fake-Page Citations`):**
    - Mọi cung trong File `03` và mọi năm trong `Luu_Nien_90_Nam/` bắt buộc đính kèm ảnh chụp tinh bàn có **mũi tên đỏ** (`generate_palace_screenshots.py`, `> 10KB`) và đủ bộ 3 khối **`Dẫn chứng (Sách · Quyển/Chương/Mục chuẩn theo references/08)` · `Kết luận cho người xem` · `Tư vấn phải làm gì`** — tuyệt đối cấm bịa số trang ảo của ấn bản không cầm trên tay.
11. **Chuẩn Xuất Bản 100% MD → PDF & Kiểm Toán Độc Lập V3.1 (`100% MD-to-PDF & Visual QA Gate`):**
    - MỌI tệp `.md` trong bộ hồ sơ (Gia đình, `00`–`09`, cuốn Trọn Bộ, và toàn bộ `Luu_Nien_90_Nam/`) bắt buộc được xuất ra tệp `.pdf` tương ứng qua `export_dossier_pdf.py` V3.1 (tiêu đề H1 tiếng Việt sạch, đồng nhất footer `QA V3.1`).
    - Trước khi bàn giao bắt buộc qua `destiny-qa-auditor` chạy `qa_dossier_auditor.py --strict-clean --require-90y --require-pdf` đạt **`Exit code 0`** và render/mở soi mắt thật trang PDF mẫu + ảnh mũi tên bằng `read_file`.
12. **Khóa Lịch 24 Tiết Khí File `05`, Đủ `12/12` Lưu Nguyệt & Sư Phạm Tuổi Nhỏ (`V3.1 Anti-Shift Lock`):**
    - Mọi bảng 12 tháng Dương lịch trong File `05` (mọi năm `2026..2028+`) bắt buộc khóa Can Chi tháng theo **ngày 15 Dương lịch / 24 Tiết Khí** (`Tháng 01 DL = Sửu`, `Tháng 02 DL = Dần`…) từ `lunar_python` — tuyệt đối cấm trộn Can Chi tháng Âm lịch vào cột tháng Dương lịch.
    - Trong `lifetime_90y_engine.py`, `Lưu Nguyệt Tử Vi` tính tuần tự đủ **12 tháng Âm lịch/năm** (`12/12` cung khác nhau, `0` nhảy cóc, `0` lặp cung), đồng bộ cung Đồng Hạn `1–5t`, và **không hiển thị cảnh báo Kim Lâu / Hoang Ốc người lớn cho tuổi nhỏ `≤ 17` tuổi**; dùng `abs(a - b)` thay vì `|a - b|` trong bảng Markdown GFM.
13. **Luôn Xuất Full Hồ Sơ + `100%` PDF → Hỏi Làm Video Tóm Tắt `8–10` Phút Thích Ứng Free/Pro (`V3.2 Full-PDF-First + Adaptive Video Gate`):**
    - Mọi yêu cầu xem Tử Vi – Bát Tự – Thần Số Học (cá nhân đơn lẻ hay cả gia đình) **LUÔN xuất kết quả đầy đủ SOP V3.2 kèm `100%` PDF** (10 file lõi `00`–`09`, `15–16` ảnh mũi tên đỏ, `90` năm trọn đời, cuốn Trọn Bộ PDF & QA `Exit code 0`) — không tự ý rút gọn bỏ PDF.
    - Ngay sau khi bàn giao và **người dùng xác nhận OK**, Agent **chủ động hỏi người dùng có muốn làm thêm Video tóm tắt `8–10` phút Full HD (`1080p` + `.srt`) hay không** (chỉ dựng video khi người dùng đồng ý).
    - Nếu người dùng đồng ý làm video, áp dụng cơ chế tự thích ứng tài nguyên theo máy (`scripts/destiny_video_pipeline.py` & `references/09-quy-trinh-video-tom-tat-menh-ly-va-fallback-mien-phi.md`):
      - **Ảnh nhân vật:** Hỏi người dùng gửi **1–3 ảnh thật** (cắt khung sạch, soi mắt thật loại sạch biển số xe/thông tin nhạy cảm); **nếu không có ảnh thật** → tự tạo **ảnh minh họa 3D/2D nghệ thuật** (`image-generator` hoặc đồ họa 2D/3D Ngũ Hành tích hợp `0đ`).
      - **Giọng đọc:** Có `ai33.pro` trên máy thì dùng `ai33.pro`; **không có** → tự fallback sang **giọng đọc miễn phí `0đ`** (`edge-tts` / `gTTS`).
      - **Nhạc nền (`15%–20%`, chuẩn `-14.0 LUFS`):** Có nhạc **Suno / Google Flow Music** hoặc file người dùng cung cấp thì dùng; **không có** → tự dùng **nhạc nền miễn phí `0đ`** (nhạc royalty-free cục bộ hoặc bộ tổng hợp Ambient Ngũ Cung sạch bản quyền tích hợp sẵn).
      - Bắt buộc qua kiểm định âm lượng `-14.0 ± 0.6 LUFS`, `0` chuyển đoạn gấp và soi mắt thật lưới ảnh `3×3` bằng `read_file` trước khi bàn giao.
