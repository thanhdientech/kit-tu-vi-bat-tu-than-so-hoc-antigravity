#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Export Dossier Markdown to Luxury A4 Print-Ready PDF (Team 16 Publishing Engine V3.0)
Sử dụng Python `markdown` + Playwright Chromium Headless đa tiến trình (Parallel Workers) để xuất 100% tệp .md -> .pdf:
  1. Tầng Gia Đình (Root): `<dossier>/PDF_Gia_Dinh/<stem>.pdf`
  2. Tầng Cá Nhân Lõi (`00`..`09`): `<member>/PDF/<stem>.pdf` + Cuốn Gộp Trọn Bộ `Tron_Bo_Ho_So_Menh_Ly_V4_<Slug>.pdf`
  3. Tầng Trọn Đời 90 Năm (`Luu_Nien_90_Nam/`):
       - `<member>/Luu_Nien_90_Nam/PDF/00_MUC_LUC_90_NAM_TRON_DOI.pdf`
       - `<member>/Luu_Nien_90_Nam/<01..09_Thap_Ky>/PDF/00_Tong_Quan_Thap_Ky_*.pdf`
       - `<member>/Luu_Nien_90_Nam/<01..09_Thap_Ky>/PDF/Nam_<YYYY>_*.pdf` (90 tệp PDF riêng từng năm!)
"""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import html as html_lib
import json
import re
import sys
import tempfile
from pathlib import Path
import markdown
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


PRINT_CSS = """
@page {
  size: A4;
  margin: 14mm 13mm 16mm 13mm;
}
* { box-sizing: border-box; }
body {
  font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, "Helvetica Neue", Arial, sans-serif;
  font-size: 9.8pt;
  line-height: 1.54;
  color: #1e293b;
  margin: 0;
  padding: 0;
}
.cover-page {
  page-break-after: always;
  min-height: 256mm;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 18mm 14mm;
  background: linear-gradient(160deg, #0b132b 0%, #162344 55%, #0f172a 100%);
  color: #f8fafc;
  border: 3px solid #d97706;
  border-radius: 10px;
  position: relative;
}
.cover-top { text-align: center; border-bottom: 1.5px solid rgba(245, 158, 11, 0.45); padding-bottom: 12mm; }
.cover-kicker { color: #fbbf24; font-size: 10.5pt; letter-spacing: 2.5px; text-transform: uppercase; font-weight: 700; margin-bottom: 6mm; }
.cover-title { font-size: 24pt; font-weight: 800; color: #ffffff; line-height: 1.25; margin: 0 0 4mm 0; }
.cover-subtitle { font-size: 12pt; color: #cbd5e1; margin: 0; }
.cover-name-box {
  margin: 10mm auto;
  padding: 8mm 10mm;
  background: rgba(245, 158, 11, 0.12);
  border: 1.5px solid #f59e0b;
  border-radius: 10px;
  text-align: center;
  width: 92%;
}
.cover-name { font-size: 22pt; font-weight: 800; color: #fbbf24; letter-spacing: 1px; margin-bottom: 3mm; }
.cover-meta { font-size: 10.5pt; color: #e2e8f0; line-height: 1.7; }
.cover-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 5mm;
  margin: 6mm 0 10mm 0;
}
.cover-card {
  background: rgba(15, 23, 42, 0.72);
  border: 1px solid rgba(148, 163, 184, 0.28);
  border-radius: 8px;
  padding: 4.5mm 5.5mm;
  font-size: 9.8pt;
}
.cover-card-lbl { color: #94a3b8; font-size: 8.5pt; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 1.5mm; }
.cover-card-val { color: #f8fafc; font-weight: 700; font-size: 10.5pt; }
.cover-footer { text-align: center; font-size: 9pt; color: #94a3b8; border-top: 1px solid rgba(148, 163, 184, 0.25); padding-top: 6mm; }

.doc-section { page-break-before: always; }
.doc-section:first-child { page-break-before: auto; }

h1 {
  font-size: 15.5pt;
  color: #0f172a;
  border-bottom: 2.5px solid #d97706;
  padding-bottom: 4px;
  margin: 0 0 9px 0;
  page-break-after: avoid;
}
h2 {
  font-size: 12.2pt;
  color: #1e3a5f;
  border-left: 4px solid #d97706;
  padding-left: 8px;
  margin: 14px 0 7px 0;
  page-break-after: avoid;
}
h3 {
  font-size: 10.8pt;
  color: #b45309;
  margin: 10px 0 5px 0;
  page-break-after: avoid;
}
h4 {
  font-size: 10pt;
  color: #0f172a;
  margin: 8px 0 4px 0;
  page-break-after: avoid;
}
p { margin: 0 0 6px 0; text-align: justify; }
ul, ol { margin: 4px 0 7px 0; padding-left: 18px; }
li { margin-bottom: 3px; }
hr { border: none; border-top: 1px solid #cbd5e1; margin: 10px 0; }

blockquote {
  margin: 9px 0 10px 0;
  padding: 8px 12px;
  background: #fffbeb;
  border-left: 4px solid #d97706;
  border-top: 1px solid #fde68a;
  border-right: 1px solid #fde68a;
  border-bottom: 1px solid #fde68a;
  border-radius: 0 6px 6px 0;
  color: #1e293b;
  font-size: 9.4pt;
  break-inside: avoid;
}
blockquote p:last-child { margin-bottom: 0; }

table {
  width: 100%;
  border-collapse: collapse;
  margin: 7px 0 11px 0;
  font-size: 8.4pt;
  line-height: 1.38;
}
thead { display: table-header-group; }
tr { break-inside: avoid; }
th, td {
  border: 1px solid #cbd5e1;
  padding: 4.5px 6px;
  vertical-align: top;
  word-wrap: break-word;
}
th {
  background: #0f172a;
  color: #f8fafc;
  font-weight: 700;
  text-align: left;
}
tbody tr:nth-child(even) { background: #f8fafc; }

img {
  display: block;
  max-width: 100%;
  max-height: 138mm;
  width: auto;
  height: auto;
  margin: 7px auto 9px auto;
  border: 1px solid #cbd5e1;
  border-radius: 6px;
  break-inside: avoid;
}
code {
  background: #f1f5f9;
  padding: 1px 4px;
  border-radius: 3px;
  font-family: Consolas, "Courier New", monospace;
  font-size: 8.6pt;
  color: #0f172a;
}
pre {
  background: #0f172a;
  color: #e2e8f0;
  padding: 8px 10px;
  border-radius: 6px;
  overflow-x: auto;
  font-size: 8.4pt;
  break-inside: avoid;
}
pre code { background: transparent; color: inherit; padding: 0; }
"""


def md_to_html_fragment(md_text: str, base_dir: Path) -> str:
    """Chuyển Markdown sang HTML và chuẩn hóa đường dẫn ảnh tương đối sang file:/// URI."""
    def _rewrite_img(match: re.Match) -> str:
        alt = match.group(1)
        rel = match.group(2).strip()
        if not rel.startswith(("http://", "https://", "file://", "data:")):
            abs_p = (base_dir / rel).resolve()
            if abs_p.is_file():
                rel = abs_p.as_uri()
        return f"![{alt}]({rel})"

    md_fixed = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", _rewrite_img, md_text)
    return markdown.markdown(
        md_fixed,
        extensions=["tables", "fenced_code", "sane_lists", "nl2br"],
    )


def build_cover_html(facts: dict) -> str:
    p = facts["profile"]
    b = facts["bazi"]
    tv = facts["tuvi"]
    nm = facts["numerology"]
    ho_ten = html_lib.escape(p["ho_ten"])
    return f"""
    <div class="cover-page">
      <div class="cover-top">
        <div class="cover-kicker">HỒ SƠ MỆNH LÝ TOÀN DIỆN • CHUẨN SOP V3.1</div>
        <h1 class="cover-title" style="border:none;color:#fff;padding:0;margin:0 0 4mm 0;">TỬ VI ĐẨU SỐ · BÁT TỰ 24 TIẾT KHÍ<br/>THẦN SỐ HỌC SONG HỆ · THIÊN CƠ ĐẠO</h1>
        <p class="cover-subtitle">Bản Xuất Bản Chuẩn Sạch · 16 Ảnh Tinh Bàn Mũi Tên · Trọn Đời 90 Năm &amp; Dẫn Chứng Cổ Thư</p>
      </div>
      <div class="cover-name-box">
        <div class="cover-name">{ho_ten.upper()}</div>
        <div class="cover-meta">
          Giới tính: <b>{html_lib.escape(tv['am_duong'])}</b> · Nơi sinh: <b>{html_lib.escape(p.get('noi_sinh', 'Việt Nam'))}</b><br/>
          Dương lịch: <b>{html_lib.escape(p['ngay_sinh_duong_lich'])}</b> lúc <b>{html_lib.escape(p['gio_sinh_duong_lich'])}</b> · Âm lịch: <b>{html_lib.escape(b['lunar_date_vi'])}</b>
        </div>
      </div>
      <div class="cover-grid">
        <div class="cover-card">
          <div class="cover-card-lbl">Tứ Trụ Bát Tự (24 Tiết Khí)</div>
          <div class="cover-card-val">{html_lib.escape(b['tu_tru_full'])}</div>
        </div>
        <div class="cover-card">
          <div class="cover-card-lbl">Nhật Chủ &amp; Bản Mệnh Nạp Âm</div>
          <div class="cover-card-val">{html_lib.escape(b['nhat_chu'])} · {html_lib.escape(b['nap_am_nam'])}</div>
        </div>
        <div class="cover-card">
          <div class="cover-card-lbl">Tử Vi Đẩu Số (Bắc Phái iztro-py)</div>
          <div class="cover-card-val">{html_lib.escape(tv['cuc'])} · Mệnh {html_lib.escape(tv.get('menh_can_chi', tv['menh_chi']))} · Thân {html_lib.escape(tv['than_cu'])}</div>
        </div>
        <div class="cover-card">
          <div class="cover-card-lbl">Thần Số Học Pythagoras &amp; Năm {nm['target_year']}</div>
          <div class="cover-card-val">Đường Đời {nm['duong_doi']} · Sứ Mệnh {nm['su_menh']} · Linh Hồn {nm['linh_hon']} · Năm CN {nm['target_year']}: Số {nm['nam_ca_nhan']}</div>
        </div>
      </div>
      <div class="cover-footer">
        Động cơ tính toán tất định Offline: iztro-py (vi-VN) · lunar_python (24 Tiết Khí) · Pythagoras Dual-Engine<br/>
        Tài liệu mang giá trị tham khảo nhận thức bản thân, chiến lược hành động và dưỡng sinh chủ động.
      </div>
    </div>
    """


def wrap_doc(body_html: str, title: str) -> str:
    return (
        f"<!DOCTYPE html><html lang='vi'><head><meta charset='UTF-8'>"
        f"<title>{html_lib.escape(title)}</title><style>{PRINT_CSS}</style>"
        f"</head><body>{body_html}</body></html>"
    )


def extract_human_title(md_text: str, fallback_stem: str) -> str:
    """Trích tiêu đề H1 tiếng Việt sạch cho header PDF (tránh hiển thị tên file gạch dưới)."""
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            clean = re.sub(r"[*_`#]", "", s[2:]).strip()
            clean = re.sub(r"\s+", " ", clean)
            if len(clean) > 64:
                clean = clean[:61].rstrip() + "..."
            return clean
    clean_fb = re.sub(r"^\d+_", "", fallback_stem).replace("_", " ").strip()
    return clean_fb[:64]


def render_html_to_pdf(page, full_html: str, out_pdf: Path, header_title: str) -> None:
    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(full_html)
        tmp_path = Path(tf.name)
    try:
        page.goto(tmp_path.as_uri(), wait_until="load")
        safe_title = html_lib.escape(header_title)
        page.pdf(
            path=str(out_pdf),
            format="A4",
            print_background=True,
            display_header_footer=True,
            margin={"top": "15mm", "bottom": "16mm", "left": "13mm", "right": "13mm"},
            header_template=(
                f"<div style='width:100%;font-size:7.3pt;color:#64748b;padding:0 13mm;"
                f"display:flex;justify-content:space-between;font-family:Segoe UI,sans-serif;'>"
                f"<span>HỒ SƠ MỆNH LÝ TOÀN DIỆN · SOP V3.1</span><span>{safe_title}</span></div>"
            ),
            footer_template=(
                "<div style='width:100%;font-size:7.3pt;color:#64748b;padding:0 13mm;"
                "display:flex;justify-content:space-between;font-family:Segoe UI,sans-serif;'>"
                "<span>Bản Xuất Bản Chuẩn Sạch · Đã Kiểm Toán QA V3.1</span>"
                "<span>Trang <span class='pageNumber'></span> / <span class='totalPages'></span></span></div>"
            ),
        )
    finally:
        tmp_path.unlink(missing_ok=True)


def _export_member_worker(member_dir_str: str, only_90y: bool = False, skip_existing: bool = False) -> tuple[str, int, int]:
    """Worker độc lập chạy 1 trình duyệt Chromium riêng cho 1 thành viên để tăng tốc gấp 4 lần."""
    member_dir = Path(member_dir_str)
    fact_files = list(member_dir.glob("facts_*.json"))
    facts = json.loads(fact_files[0].read_text(encoding="utf-8")) if fact_files else None
    ho_ten = facts["profile"]["ho_ten"] if facts else member_dir.name
    slug = member_dir.name

    core_count = 0
    y90_count = 0

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1240, "height": 1754})

        # A. 10 tệp lõi + 1 cuốn Gộp Trọn Bộ (nếu không bật --only-90y)
        if not only_90y:
            md_files = sorted(member_dir.glob("*.md"))
            pdf_sub = member_dir / "PDF"
            pdf_sub.mkdir(parents=True, exist_ok=True)
            combined_parts = [build_cover_html(facts)] if facts else []

            for md_path in md_files:
                md_txt = md_path.read_text(encoding="utf-8")
                frag = md_to_html_fragment(md_txt, member_dir)
                clean_h = extract_human_title(md_txt, md_path.stem)
                out_single = pdf_sub / f"{md_path.stem}.pdf"
                if not (skip_existing and out_single.is_file() and out_single.stat().st_size > 1000):
                    render_html_to_pdf(page, wrap_doc(frag, clean_h), out_single, clean_h)
                combined_parts.append(f"<div class='doc-section'>{frag}</div>")
                core_count += 1

            out_master = member_dir / f"Tron_Bo_Ho_So_Menh_Ly_{slug}.pdf"
            if not (skip_existing and out_master.is_file() and out_master.stat().st_size > 10000):
                render_html_to_pdf(
                    page,
                    wrap_doc("\n".join(combined_parts), f"Trọn Bộ Hồ Sơ Mệnh Lý — {ho_ten}"),
                    out_master,
                    f"Trọn Bộ Hồ Sơ — {ho_ten}",
                )
            core_count += 1

        # B. Toàn bộ cây Luu_Nien_90_Nam/ (Mục lục 90 năm + 9 Tổng quan thập kỷ + 90 tệp từng năm)
        ln_root = member_dir / "Luu_Nien_90_Nam"
        if ln_root.is_dir():
            # 1. Mục lục 90 năm ở gốc Luu_Nien_90_Nam
            for top_md in sorted(ln_root.glob("*.md")):
                out_pdf = ln_root / "PDF" / f"{top_md.stem}.pdf"
                if not (skip_existing and out_pdf.is_file() and out_pdf.stat().st_size > 1000):
                    t_txt = top_md.read_text(encoding="utf-8")
                    clean_h = extract_human_title(t_txt, top_md.stem)
                    frag = md_to_html_fragment(t_txt, top_md.parent)
                    render_html_to_pdf(page, wrap_doc(frag, clean_h), out_pdf, clean_h)
                y90_count += 1

            # 2. Từng thư mục thập kỷ (01_Thap_Ky_... .. 09_Thap_Ky_...)
            for dec_dir in sorted(d for d in ln_root.iterdir() if d.is_dir() and d.name != "PDF"):
                pdf_dir = dec_dir / "PDF"
                pdf_dir.mkdir(parents=True, exist_ok=True)
                for md_path in sorted(dec_dir.glob("*.md")):
                    out_pdf = pdf_dir / f"{md_path.stem}.pdf"
                    if not (skip_existing and out_pdf.is_file() and out_pdf.stat().st_size > 1000):
                        m_txt = md_path.read_text(encoding="utf-8")
                        clean_h = extract_human_title(m_txt, md_path.stem)
                        frag = md_to_html_fragment(m_txt, dec_dir)
                        render_html_to_pdf(page, wrap_doc(frag, clean_h), out_pdf, clean_h)
                    y90_count += 1

        browser.close()

    return ho_ten, core_count, y90_count


def export_root_family(ddir: Path, skip_existing: bool = False) -> int:
    root_mds = sorted(ddir.glob("*.md"))
    if not root_mds:
        return 0
    root_pdf_dir = ddir / "PDF_Gia_Dinh"
    root_pdf_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1240, "height": 1754})
        for root_md in root_mds:
            out_rpdf = root_pdf_dir / f"{root_md.stem}.pdf"
            if not (skip_existing and out_rpdf.is_file() and out_rpdf.stat().st_size > 1000):
                r_txt = root_md.read_text(encoding="utf-8")
                clean_h = extract_human_title(r_txt, root_md.stem)
                frag = md_to_html_fragment(r_txt, ddir)
                render_html_to_pdf(page, wrap_doc(frag, clean_h), out_rpdf, clean_h)
            count += 1
        browser.close()
    print(f"[OK] Gia đình (Root): Đã xuất {count} PDF tại {root_pdf_dir}")
    return count


def main() -> int:
    parser = argparse.ArgumentParser(description="Xuất PDF chuẩn sách in A4 cho 100% tệp MD (Team 16 V3.0)")
    parser.add_argument("--dossier-dir", type=str, required=True, help="Thư mục gốc bộ hồ sơ (vd: Ho_So_Menh_Ly)")
    parser.add_argument("--workers", type=int, default=4, help="Số tiến trình Chromium chạy song song (mặc định 4)")
    parser.add_argument("--only-90y", action="store_true", help="Chỉ xuất PDF cho cây Luu_Nien_90_Nam (giữ nguyên PDF lõi)")
    parser.add_argument("--skip-existing", action="store_true", help="Bỏ qua PDF đã tồn tại và hợp lệ")
    args = parser.parse_args()

    ddir = Path(args.dossier_dir).resolve()
    total_pdfs = 0

    is_single_member_dir = bool(list(ddir.glob("facts_*.json")))
    if not args.only_90y and not is_single_member_dir:
        total_pdfs += export_root_family(ddir, skip_existing=args.skip_existing)

    members = [sub for sub in sorted(ddir.iterdir()) if sub.is_dir() and list(sub.glob("facts_*.json"))]
    if not members and is_single_member_dir:
        members = [ddir]

    max_workers = max(1, min(args.workers, len(members))) if members else 1
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futs = {
            pool.submit(_export_member_worker, str(m), args.only_90y, args.skip_existing): m
            for m in members
        }
        for fut in as_completed(futs):
            ho_ten, core_c, y90_c = fut.result()
            total_pdfs += core_c + y90_c
            print(f"[OK] {ho_ten}: {core_c} PDF lõi + {y90_c} PDF Lưu Niên 90 Năm (Tổng: {core_c + y90_c} PDF)")

    print(f"[DONE] TỔNG CỘNG ĐÃ XỬ LÝ: {total_pdfs} TỆP PDF THÀNH CÔNG (Exit code 0)!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
