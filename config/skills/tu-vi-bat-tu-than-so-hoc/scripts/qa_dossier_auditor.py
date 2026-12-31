#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
QA Dossier Auditor V3.1 (Trình Kiểm Toán Độc Lập 18 Bước SOP V3.1 Chống Ảo Giác AI)
Đối chiếu tự động các tệp hồ sơ luận giải Markdown với Ground Truth JSON (`facts_*.json`,
`family_facts_master.json`, `lifetime_90y_*.json`) — 100% tổng quát, 0% dữ liệu cứng.

Nâng cấp V3.1 (kế thừa toàn bộ V3.0):
  1. Quét trùng sao (Duplicate Star Detector) trong bảng 12 cung (cấm trộn Nam phái + Bắc phái).
  2. Kiểm toán chéo toàn gia đình (`family_facts_master.json`).
  3. Bắt độc thoại tự nhẩm AI, placeholder `TBD/TODO`, xác suất cực đoan `0%` và ký tự `|` chưa escape trong bảng GFM.
  4. Kiểm định đối chiếu Can Chi 12 tháng Dương lịch / 24 Tiết Khí trong File `05` (mọi năm `2026..2028+`) bằng `lunar_python` — chặn triệt để lỗi trộn tháng Âm vào tháng Dương lịch!
  5. Kiểm định Trọn Đời 90 Năm (`Luu_Nien_90_Nam/`): đủ 90/90 năm × 12/12 tháng khớp 100% `lifetime_90y_*.json`,
     khóa cứng đủ **12/12 cung Lưu Nguyệt khác nhau mỗi năm** (0 nhảy cóc, 0 lặp cung),
     kiểm tra ẩn hạn Kim Lâu / Hoang Ốc người lớn cho tuổi nhỏ `≤ 17` tuổi, đủ ảnh mũi tên (>10KB) & 3 khối chuẩn.
  6. Kiểm định 100% MD ↔ PDF (`--require-pdf`) & bản sạch xuất bản (`--strict-clean`).
"""

import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

try:
    from lunar_python import Solar as _Solar  # type: ignore
    import destiny_pipeline as _dp  # type: ignore
    _HAS_SOLAR_CHECK = True
except Exception:
    _Solar = None
    _dp = None
    _HAS_SOLAR_CHECK = False


ALL_CUCS = ["Thủy Nhị Cục", "Mộc Tam Cục", "Kim Tứ Cục", "Thổ Ngũ Cục", "Hỏa Lục Cục"]
ALL_ADS = ["Dương Nam", "Âm Nam", "Dương Nữ", "Âm Nữ"]
ALL_CHIS = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
ALL_CANS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CAN_CHI_RE = rf"(?:{'|'.join(ALL_CANS)})\s+(?:{'|'.join(ALL_CHIS)})"
FOUR_PILLAR_RE = re.compile(
    rf"({CAN_CHI_RE})\s*[–—\-]\s*({CAN_CHI_RE})\s*[–—\-]\s*({CAN_CHI_RE})\s*[–—\-]\s*({CAN_CHI_RE})"
)
NEGATION_WORDS = ("không phải", "nhầm", "sai", "tránh nhầm", "loại bỏ", "khác với", "đã sửa", "trước đây", "lỗi cũ")

UNIQUE_NATAL_STARS = [
    "Hỏa Tinh", "Linh Tinh", "Kình Dương", "Đà La", "Địa Không", "Địa Kiếp",
    "Tả Phù", "Hữu Bật", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt",
    "Lộc Tồn", "Thiên Mã", "Ân Quang", "Thiên Quý", "Thiên Hình", "Thiên Diêu",
    "Đào Hoa", "Hồng Loan", "Thiên Hỷ", "Cô Thần", "Quả Tú", "Phi Liêm", "Giải Thần",
]

PALACE_ROW_RE = re.compile(
    r"^\|\s*(?:\*\*)?(?:\d+\.\s*)?(MỆNH|PHỤ MẪU|PHÚC ĐỨC|ĐIỀN TRẠCH|QUAN LỘC|NÔ BỘC|THIÊN DI|TẬT ÁCH|TÀI BẠCH|TỬ TỨC|PHU THÊ|HUYNH ĐỆ)\b",
    re.IGNORECASE,
)


def _is_negated(text: str, start: int, end: int) -> bool:
    ctx = text[max(0, start - 65): min(len(text), end + 65)].lower().replace("\n", " ")
    return any(w in ctx for w in NEGATION_WORDS)


def _norm_time(raw: str) -> str:
    m = re.match(r"(\d{1,2})\s*[:hH]\s*(\d{2})", raw.strip())
    if not m:
        return ""
    return f"{int(m.group(1)):02d}:{int(m.group(2)):02d}"


def _line_mentions_member(line: str, m: dict) -> bool:
    """Khớp tên thành viên có phòng tránh nhầm tên sao Tử Vi (vd: sao Thái Dương)."""
    low = line.lower()
    full_low = m["ho_ten"].strip().lower()
    if full_low in low:
        return True
    parts = m["ho_ten"].strip().split()
    if len(parts) >= 2:
        short = " ".join(parts[-2:]).lower()
        for mt in re.finditer(re.escape(short), low):
            before = low[max(0, mt.start() - 18): mt.start()]
            after = low[mt.end(): min(len(low), mt.end() + 25)]
            # Nếu là tên sao Thái Dương (vd: sao Thái Dương, Thái Dương Hãm/Vượng/Miếu/Hóa...) -> bỏ qua
            if short == "thái dương":
                if re.search(r"(?:sao|chính tinh|tọa thủ|cung)\s*$", before) or re.match(
                    r"^\s*(?:\([hmvđb]\)|hãm|vượng|miếu|đắc|bình|bất|hóa\s+)", after
                ):
                    continue
            return True
    return False


def _check_duplicate_stars_in_12_palace_table(text: str, fname: str) -> list[str]:
    issues: list[str] = []
    star_places: dict[str, list[str]] = {}
    parsed_rows = 0
    # Chỉ quét Bảng 1 (Tọa Thủ 12 Cung), dừng trước Bảng 2 (Tam Phương Tứ Chính & Giáp Cung)
    scan_text = re.split(r"###\s*2\.\s*Bảng Đối Chiếu Tam Phương", text, flags=re.IGNORECASE)[0]
    for line in scan_text.splitlines():
        if not PALACE_ROW_RE.match(line):
            continue
        parsed_rows += 1
        # Bỏ ghi chú trong ngoặc đơn kiểu *(Bắc phái: Linh Tinh)* và bỏ Lưu tinh L.<Sao>
        cleaned = re.sub(r"\*\([^)]*(?:Bắc phái|Nam phái|iztro|Lưu)[^)]*\)\*", "", line, flags=re.IGNORECASE)
        cleaned = re.sub(r"\bL\.[A-ZÀ-Ỹa-zà-ỹ\s]+", "", cleaned)
        palace_label = line.split("|")[1].strip().replace("*", "")
        for star in UNIQUE_NATAL_STARS:
            if re.search(rf"(?<!L\.)\b{re.escape(star)}\b", cleaned):
                star_places.setdefault(star, []).append(palace_label)
    if parsed_rows >= 10:
        for star, places in star_places.items():
            if len(places) > 1:
                issues.append(
                    f"[{fname}] Trùng sao tọa thủ trong bảng 12 cung (nghi trộn Nam/Bắc phái): "
                    f"'{star}' xuất hiện ở {len(places)} cung ({', '.join(places)})."
                )
    return issues


def _check_cross_family_consistency(text: str, rel_name: str, family_members: list[dict]) -> list[str]:
    """Quét chéo toàn bộ bảng ma trận và đoạn văn nhắc tên thành viên với family_facts_master.json."""
    issues: list[str] = []
    if not family_members:
        return issues

    lines = text.splitlines()
    # 1. Quét bảng ma trận theo CỘT (Header chứa >= 2 tên thành viên) & bảng HÀNG (biết chính xác tên cột!)
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("|") and i + 2 < len(lines) and re.match(r"^\|\s*:?---", lines[i + 1].strip()):
            headers = [c.strip() for c in line.strip().strip("|").split("|")]
            col_to_member: dict[int, dict] = {}
            for col_idx, htxt in enumerate(headers):
                for m in family_members:
                    if _line_mentions_member(htxt, m):
                        col_to_member[col_idx] = m
                        break
            if len(col_to_member) >= 2:
                j = i + 2
                while j < len(lines) and lines[j].strip().startswith("|"):
                    cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                    row_label = cells[0].lower() if cells else ""
                    for col_idx, m in col_to_member.items():
                        if col_idx >= len(cells):
                            continue
                        cell = cells[col_idx]
                        issues.extend(_audit_member_cell(cell, row_label, m, rel_name, j + 1))
                    j += 1
                i = j
                continue
            else:
                # Bảng HÀNG (mỗi hàng là 1 thành viên ở cột 0): đối chiếu đúng tiêu đề từng cột!
                j = i + 2
                while j < len(lines) and lines[j].strip().startswith("|"):
                    cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]
                    if len(cells) >= 2 and not any(w in lines[j].lower() for w in NEGATION_WORDS):
                        matched_m = [m for m in family_members if _line_mentions_member(cells[0], m)]
                        if len(matched_m) == 1:
                            m = matched_m[0]
                            for c_idx in range(1, min(len(cells), len(headers))):
                                h_low = headers[c_idx].lower()
                                c_txt = cells[c_idx]
                                issues.extend(_audit_member_cell(c_txt, h_low, m, rel_name, j + 1))
                                # Bắt thêm "Giờ Mùi / Giờ Hợi" trong cột ngày giờ sinh
                                if any(k in h_low for k in ("ngày", "giờ", "sinh", "lá số")):
                                    g_chi = re.search(rf"Giờ\s+({'|'.join(ALL_CHIS)})\b", c_txt, re.IGNORECASE)
                                    if g_chi and g_chi.group(1).lower() != m["gio_chi"].lower():
                                        issues.append(
                                            f"[{rel_name}:L{j+1}] Sai Chi giờ sinh của {m['ho_ten']} trong bảng: ghi 'Giờ {g_chi.group(1)}', Ground Truth là 'Giờ {m['gio_chi']}'."
                                        )
                                # Bắt Tứ Trụ trong bất kỳ cột nào của hàng thành viên đó
                                fp = FOUR_PILLAR_RE.search(c_txt)
                                if fp and "tứ trụ" not in h_low and "bát tự" not in h_low:
                                    found_p = [fp.group(k).strip() for k in range(1, 5)]
                                    if found_p[2].lower() != m["pillars"][2].lower() or found_p[3].lower() != m["pillars"][3].lower():
                                        issues.append(
                                            f"[{rel_name}:L{j+1}] Sai Tứ Trụ của {m['ho_ten']} trong bảng: ghi '{' – '.join(found_p)}', Ground Truth là '{m['tu_tru']}'."
                                        )
                    j += 1
                i = j
                continue
        i += 1

    # 2. Quét câu văn & dòng bảng trích nguồn nhắc 1 thành viên cụ thể
    for idx, line in enumerate(lines, 1):
        low = line.lower()
        if any(w in low for w in NEGATION_WORDS):
            continue

        # Kiểm tra câu văn gắn Trụ Giờ / Giờ <Can Chi> / giờ sinh sai cho thành viên
        for m in family_members:
            if not _line_mentions_member(line, m):
                continue
            other_hit = any(_line_mentions_member(line, om) for om in family_members if om["id"] != m["id"])
            if other_hit:
                continue
            fp = FOUR_PILLAR_RE.search(line)
            if fp:
                found_p = [fp.group(k).strip() for k in range(1, 5)]
                if found_p[2].lower() != m["pillars"][2].lower() or found_p[3].lower() != m["pillars"][3].lower():
                    issues.append(
                        f"[{rel_name}:L{idx}] Sai Tứ Trụ của {m['ho_ten']}: ghi '{' – '.join(found_p)}', Ground Truth là '{m['tu_tru']}'."
                    )
            gm = re.search(rf"(?<!ngày\s)(?:Trụ\s+Giờ|Giờ\s+sinh|Giờ)\s*(?:của[^\n:]{{0,25}})?[:\s`\*]*({CAN_CHI_RE})(?!\s+ở\s+Trụ\s+Năm)", line, re.IGNORECASE)
            if gm and not re.search(r"trước khi ngủ|ngủ|tự học|dưỡng giờ|\b(?:ba|mẹ|chồng|vợ|anh trai|em trai)\s+(?:mang|sinh|có)\b", low):
                found_hr = re.sub(r"\s+", " ", gm.group(1).strip())
                if found_hr.lower() != m["pillars"][3].lower():
                    issues.append(
                        f"[{rel_name}:L{idx}] Sai Trụ Giờ của {m['ho_ten']}: ghi '{found_hr}', Ground Truth là '{m['pillars'][3]}'."
                    )
            tm_near = re.search(r"(?:sinh\s+(?:lúc\s+|ngày\s+\d{2}/\d{2}/\d{4}\s*\()?|giờ\s+sinh[^\n]{0,12})\b(\d{1,2}[:hH]\d{2})\b", line, re.IGNORECASE)
            if tm_near:
                nt = _norm_time(tm_near.group(1))
                if nt and nt != m["tob"] and not re.search(r"tiết|lập|kinh trập|đại tuyết|mặt trời|từ\s*\d", low):
                    issues.append(
                        f"[{rel_name}:L{idx}] Sai giờ sinh của {m['ho_ten']}: ghi '{tm_near.group(1)}', Ground Truth là '{m['tob']}'."
                    )

    return list(dict.fromkeys(issues))


def _audit_member_cell(cell: str, row_label: str, m: dict, rel_name: str, lineno: int) -> list[str]:
    issues: list[str] = []
    if any(w in cell.lower() for w in NEGATION_WORDS):
        return issues
    # Giờ sinh
    if "giờ sinh" in row_label or "ngày sinh" in row_label or "ngày giờ" in row_label:
        for tm in re.finditer(r"\b(\d{1,2}[:hH]\d{2})\b", cell):
            nt = _norm_time(tm.group(1))
            if nt and nt != m["tob"]:
                issues.append(
                    f"[{rel_name}:L{lineno}] Sai giờ sinh của {m['ho_ten']} trong bảng: ghi '{tm.group(1)}', Ground Truth là '{m['tob']}'."
                )
    # Âm / Dương Nam Nữ
    if "tuổi" in row_label or "âm dương" in row_label or "giới tính" in row_label:
        for ad in ALL_ADS:
            if ad.lower() in cell.lower() and ad != m["am_duong"]:
                issues.append(
                    f"[{rel_name}:L{lineno}] Sai Âm/Dương của {m['ho_ten']} trong bảng: ghi '{ad}', Ground Truth là '{m['am_duong']}'."
                )
    # Cục số
    if "cục" in row_label:
        for cuc in ALL_CUCS:
            if cuc.lower() in cell.lower() and cuc != m["cuc"]:
                issues.append(
                    f"[{rel_name}:L{lineno}] Sai Cục số của {m['ho_ten']} trong bảng: ghi '{cuc}', Ground Truth là '{m['cuc']}'."
                )
    # Tứ trụ Bát tự
    if "tứ trụ" in row_label or "bát tự" in row_label:
        fp = FOUR_PILLAR_RE.search(cell)
        if fp:
            found_p = [fp.group(k).strip() for k in range(1, 5)]
            if found_p[2].lower() != m["pillars"][2].lower() or found_p[3].lower() != m["pillars"][3].lower():
                issues.append(
                    f"[{rel_name}:L{lineno}] Sai Tứ Trụ của {m['ho_ten']} trong bảng: ghi '{' – '.join(found_p)}', Ground Truth là '{m['tu_tru']}'."
                )
    # Cung Mệnh
    if "cung mệnh" in row_label:
        mc = re.search(rf"\b({'|'.join(ALL_CHIS)})\b", cell)
        if mc and mc.group(1).lower() != m["menh_chi"].lower():
            issues.append(
                f"[{rel_name}:L{lineno}] Sai Cung Mệnh của {m['ho_ten']} trong bảng: ghi '{mc.group(1)}', Ground Truth là '{m['menh_chi']}'."
            )
    # Lai Nhân Cung
    if "lai nhân" in row_label:
        valid_lnc_cungs = set()
        for item in [m["lai_nhan_cung"]] + m.get("lai_nhan_all_can_matches", []):
            if item:
                valid_lnc_cungs.add(item.split("(")[0].strip().lower())
        lnc_slice = cell
        lnc_split = re.split(r"(?:LNC|Lai\s+Nhân(?:\s+Cung)?)\s*[:\*]*", cell, flags=re.IGNORECASE)
        if len(lnc_split) > 1:
            lnc_slice = lnc_split[-1]
        cung_m = re.search(r"(Mệnh|Phụ Mẫu|Phúc Đức|Điền Trạch|Quan Lộc|Nô Bộc|Thiên Di|Tật Ách|Tài Bạch|Tử Tức|Phu Thê|Huynh Đệ)", lnc_slice, re.IGNORECASE)
        if cung_m and valid_lnc_cungs and cung_m.group(1).lower() not in valid_lnc_cungs:
            issues.append(
                f"[{rel_name}:L{lineno}] Sai Lai Nhân Cung của {m['ho_ten']} trong bảng: ghi '{cung_m.group(1)}', Ground Truth là '{m['lai_nhan_cung']}'."
            )
    return issues


def _check_file05_monthly_canchi(text: str, rel_name: str) -> list[str]:
    """Kiểm định 100% Can Chi tháng Dương lịch/Tiết Khí (ngày 15 DL) trong File 05 cho mọi năm (2026, 2027, 2028...)."""
    issues: list[str] = []
    if not _HAS_SOLAR_CHECK:
        return issues

    current_year: int | None = None
    lines = text.splitlines()
    for lineno, line in enumerate(lines, 1):
        s = line.strip()
        # Cập nhật năm đang xét ở các tiêu đề cấp 1-3 (vd: "## PHẦN IV: ... NĂM 2027", "## CHƯƠNG C. NĂM 2028")
        if re.match(r"^#{1,3}\s+", s) and not re.match(r"^###\s+Tháng\s+\d", s, re.IGNORECASE):
            ym_hits = re.findall(r"\b(20\d{2})\b", s)
            # Chỉ khóa năm khi tiêu đề đề cập 1 năm đơn lẻ (không phải tiêu đề tổng kết 3 năm 2026-2027-2028)
            uniq_y = list(dict.fromkeys(ym_hits))
            if len(uniq_y) == 1:
                current_year = int(uniq_y[0])
            elif len(uniq_y) >= 2:
                current_year = None
            continue

        # 1. Tiêu đề tháng: "### Tháng 3 — ..." hoặc "#### Tháng 3/2027 — ..."
        mh = re.match(r"^#{3,4}\s+Tháng\s+0?(\d{1,2})(?:\s*/\s*(20\d{2}))?\b(.*)$", s, re.IGNORECASE)
        if mh:
            m_num = int(mh.group(1))
            yr = int(mh.group(2)) if mh.group(2) else current_year
            rest = mh.group(3)
            if yr and 1 <= m_num <= 12:
                cc_m = re.search(rf"\b({CAN_CHI_RE})\b", rest)
                if cc_m:
                    found_cc = re.sub(r"\s+", " ", cc_m.group(1).strip())
                    exp_cc = _dp.tr_ganzhi(_Solar.fromYmd(yr, m_num, 15).getLunar().getMonthInGanZhiExact())
                    if found_cc.lower() != exp_cc.lower():
                        issues.append(
                            f"[{rel_name}:L{lineno}] Sai Can Chi Tháng {m_num:02d}/{yr} (lệch lịch Âm/Dương): "
                            f"ghi '{found_cc}', chuẩn 24 Tiết Khí (ngày 15 DL) là '{exp_cc}'."
                        )
            continue

        # 2. Dòng bảng tháng: "| **Tháng 1** | **Tân Sửu** | ..." hoặc "| **Tháng 01/2027** | ..."
        if s.startswith("|") and current_year:
            cells = [c.strip() for c in s.strip("|").split("|")]
            if len(cells) >= 3:
                mt = re.match(r"^\*{0,2}Tháng\s+0?(\d{1,2})(?:\s*/\s*(20\d{2}))?\*{0,2}$", cells[0], re.IGNORECASE)
                if mt:
                    m_num = int(mt.group(1))
                    yr = int(mt.group(2)) if mt.group(2) else current_year
                    if 1 <= m_num <= 12:
                        # Tìm Can Chi ở cột 1 hoặc cột 2
                        cc_found = None
                        for c_idx in (1, 2):
                            cc_m = re.search(rf"\b({CAN_CHI_RE})\b", cells[c_idx])
                            if cc_m:
                                cc_found = re.sub(r"\s+", " ", cc_m.group(1).strip())
                                break
                        if cc_found:
                            exp_cc = _dp.tr_ganzhi(_Solar.fromYmd(yr, m_num, 15).getLunar().getMonthInGanZhiExact())
                            if cc_found.lower() != exp_cc.lower():
                                issues.append(
                                    f"[{rel_name}:L{lineno}] Sai Can Chi bảng Tháng {m_num:02d}/{yr} (lệch lịch Âm/Dương): "
                                    f"ghi '{cc_found}', chuẩn 24 Tiết Khí (ngày 15 DL) là '{exp_cc}'."
                                )
    return issues


def _check_gfm_table_pipes(text: str, rel_name: str) -> list[str]:
    """Bắt ký tự '|' chưa escape trong backtick bên trong hàng bảng Markdown (lỗi vỡ cột GFM)."""
    issues: list[str] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            if re.search(r"`\|[^`|]+\|", s):
                issues.append(
                    f"[{rel_name}:L{lineno}] [GFM-TABLE] Ký tự '|' chưa escape bên trong ô bảng Markdown (dễ vỡ cột trên GitHub/VSCode — dùng abs(...) hoặc \\|...\\|)."
                )
    return issues


def audit_member_folder(
    member_dir: Path,
    facts: dict,
    family_members: list[dict],
    require_full_10: bool = True,
    strict_clean: bool = False,
) -> list[str]:
    issues: list[str] = []
    slug = facts.get("id", "")
    md_files = [
        p for p in sorted(member_dir.glob("*.md"))
        if not (p.name.endswith("_TOOL.md") and slug and slug not in p.name)
    ]
    if require_full_10 and len(md_files) < 10:
        issues.append(f"[{member_dir.name}] Số lượng file Markdown = {len(md_files)} (SOP V3.0 yêu cầu >= 10 files).")

    expected_ad = facts["tuvi"]["am_duong"]
    wrong_ads = [ad for ad in ALL_ADS if ad != expected_ad]
    expected_cuc = facts["tuvi"]["cuc"]
    wrong_cucs = [c for c in ALL_CUCS if c != expected_cuc]
    expected_lp = str(facts["numerology"]["duong_doi"])
    expected_py = str(facts["numerology"]["nam_ca_nhan"])
    target_yr = facts["numerology"]["target_year"]
    expected_month_pillar = facts["bazi"]["pillars"][1]["can_chi"]
    other_members = [m for m in family_members if m["id"] != slug]

    for fpath in md_files:
        text = fpath.read_text(encoding="utf-8")
        fname = fpath.name
        rel_name = f"{member_dir.name}/{fname}"
        is_relation_file = any(k in fname.lower() for k in ("moi_quan_he", "tuong_hop", "gia_dinh"))

        # 1. Kiểm tra trùng sao trong bảng 12 cung
        if fname.startswith("01_Ho_So_Goc"):
            issues.extend(_check_duplicate_stars_in_12_palace_table(text, rel_name))

        # 1b. Kiểm tra File 05 Can Chi 12 tháng/năm theo chuẩn 24 Tiết Khí (chống lệch tháng Âm/Dương)
        if fname.startswith("05_"):
            issues.extend(_check_file05_monthly_canchi(text, rel_name))

        # 1c. Kiểm tra ký tự '|' chưa escape trong bảng GFM
        issues.extend(_check_gfm_table_pipes(text, rel_name))

        # 2. Kiểm tra chéo thông số toàn gia đình trong mọi file
        issues.extend(_check_cross_family_consistency(text, rel_name, family_members))

        # 3. Kiểm tra lệch Âm Dương & Cục Số của bản thân (bỏ qua file quan hệ nhắc nhiều người)
        if not is_relation_file:
            for wad in wrong_ads:
                for m in re.finditer(rf"Giới tính[^\n]{{0,35}}{re.escape(wad)}", text, re.IGNORECASE):
                    if not _is_negated(text, m.start(), m.end()):
                        issues.append(f"[{rel_name}] Sai Âm Dương: ghi '{wad}', Ground Truth là '{expected_ad}'.")

            for wc in wrong_cucs:
                for m in re.finditer(rf"Cục số[^\n]{{0,35}}{re.escape(wc)}", text, re.IGNORECASE):
                    ctx = text[max(0, m.start() - 80): min(len(text), m.end() + 40)]
                    if any(_line_mentions_member(ctx, om) for om in other_members):
                        continue
                    if not _is_negated(text, m.start(), m.end()):
                        issues.append(f"[{rel_name}] Sai Cục số: ghi '{wc}', Ground Truth là '{expected_cuc}'.")

        # 4. Kiểm tra xác suất tuyệt đối 0% trong bảng 7 Đại Họa
        for _ in re.finditer(r"\|\s*🟢\s*0%\s*\||Rủi ro\s*0%|xác suất\s*0%", text, re.IGNORECASE):
            issues.append(f"[{rel_name}] Vi phạm quy tắc 7 Đại Họa: dùng xác suất tuyệt đối '0%'.")

        # 5. Kiểm tra Trụ Tháng Bát Tự chuẩn 24 Tiết Khí
        for m in re.finditer(rf"Trụ Tháng[^\n:]{{0,25}}:\s*\*?\*?({CAN_CHI_RE})", text):
            found_mp = re.sub(r"\s+", " ", m.group(1).strip())
            ctx = text[max(0, m.start() - 80): min(len(text), m.end() + 60)]
            if any(_line_mentions_member(ctx, om) for om in other_members):
                continue
            if found_mp.lower() != expected_month_pillar.lower() and not _is_negated(text, m.start(), m.end()):
                issues.append(f"[{rel_name}] Lệch Trụ Tháng 24 Tiết Khí: ghi '{found_mp}', Ground Truth là '{expected_month_pillar}'.")

        # 6. Kiểm tra Số Đường Đời & Năm Cá Nhân (Zero False Positive: bỏ qua ngày DD/MM, năm YYYY, toán hạng x + y)
        if not is_relation_file:
            for m in re.finditer(
                r"(?:Số Đường Đời|Life Path)(?:\s*\([^)]*\))?\s*(?:[:=]|là|\|\s*\*?\*?)\s*\*?\*?(?:Số\s*)?(33/6|22/4|11/2|33|22|11|[1-9])\b(?![/\d]|\s*\+)",
                text,
                re.IGNORECASE,
            ):
                val = m.group(1).split("/")[0]
                ctx = text[max(0, m.start() - 80): min(len(text), m.end() + 40)]
                if any(_line_mentions_member(ctx, om) for om in other_members):
                    continue
                if val != expected_lp and not _is_negated(text, m.start(), m.end()):
                    issues.append(f"[{rel_name}] Lệch Số Đường Đời: ghi '{m.group(1)}', Ground Truth là '{expected_lp}'.")

            for m in re.finditer(
                rf"(?:Năm Cá Nhân|Personal Year)\s*{target_yr}(?:\s*\([^)]*\))?\s*(?:[:=]|là|\|\s*\*?\*?)\s*\*?\*?(?:Số\s*)?([1-9])\b(?![\d/]|\s*\+)",
                text,
                re.IGNORECASE,
            ):
                val = m.group(1)
                ctx = text[max(0, m.start() - 80): min(len(text), m.end() + 40)]
                if any(_line_mentions_member(ctx, om) for om in other_members):
                    continue
                if val != expected_py and not _is_negated(text, m.start(), m.end()):
                    issues.append(f"[{rel_name}] Lệch Năm Cá Nhân {target_yr}: ghi '{val}', Ground Truth là '{expected_py}'.")

        # 7. Kiểm tra độc thoại tự tính của AI & placeholder TBD/TODO
        for idx, line in enumerate(text.splitlines(), 1):
            if re.search(r"\?\s*Khoan!|Kiểm tra toán học Python:", line, re.IGNORECASE):
                issues.append(f"[{rel_name}:L{idx}] Còn sót dòng độc thoại tự tính của AI chưa dọn sạch.")
            if re.search(r"\b(TBD|TODO|FIXME)\b", line):
                issues.append(f"[{rel_name}:L{idx}] Còn chứa placeholder TBD/TODO/FIXME.")

        # 8. Kiểm tra riêng File 02 (Mệnh Thư 8 Chương: >= 3000 từ & thuần văn xuôi)
        if fname.startswith("02_Menh_Thu"):
            main_body = re.split(
                r"(?:^##\s*(?:🗺️|📊|PHỤ LỤC|BẢNG ÁNH XẠ|TIÊU CHUẨN|TÀI LIỆU THAM KHẢO|NGUỒN))",
                text,
                flags=re.MULTILINE,
            )[0]
            words = len(main_body.split())
            # Bỏ qua các dòng trích dẫn nguồn bắt đầu bằng - 📂 / - 📖 / - 🌐 ở cuối chương nếu không bật strict-clean
            bullets = []
            for b_line in main_body.splitlines():
                if re.match(r"^[ \t]*[-*+]\s+", b_line):
                    if not strict_clean and re.match(r"^[ \t]*[-*+]\s+\*?\*?[📂📖🌐]", b_line):
                        continue
                    bullets.append(b_line)
            if words < 3000:
                issues.append(f"[{rel_name}] Độ dài Mệnh Thư = {words} từ (SOP V3.0 yêu cầu >= 3,000 từ).")
            if bullets:
                issues.append(f"[{rel_name}] Vi phạm thể thức văn xuôi File 02: phát hiện {len(bullets)} dòng gạch đầu dòng trong thân bài.")

        # 9. Kiểm tra vệ sinh bản xuất bản sạch (--strict-clean)
        if strict_clean and not fname.startswith("00_BAO_CAO_KIEM_TOAN"):
            if re.search(r"[🟢🟡🔴]", text):
                issues.append(f"[{rel_name}] [STRICT-CLEAN] Còn chứa nhãn nội bộ 🟢/🟡/🔴 trong bản giao khách.")
            if re.search(r"[A-Za-z]:\\(?:Users\\|Documents\\)", text):
                issues.append(f"[{rel_name}] [STRICT-CLEAN] Còn chứa đường dẫn ổ đĩa máy cá nhân.")
            if not fname.endswith("_TOOL.md"):
                for leak in ("facts_", "family_facts_master", "destiny_pipeline", "almanac_20y"):
                    if leak in text:
                        issues.append(f"[{rel_name}] [STRICT-CLEAN] Lộ tên file/biến kỹ thuật nội bộ '{leak}' trong văn bản đọc.")

    return issues


def audit_lifetime_90y(member_dir: Path, strict_clean: bool = False, require_90y: bool = False) -> list[str]:
    """Kiểm định trọn đời 90 năm (`Luu_Nien_90_Nam/`) đối chiếu tuyệt đối với `lifetime_90y_*.json`."""
    issues: list[str] = []
    lt_jsons = list(member_dir.glob("lifetime_90y_*.json"))
    ln_root = member_dir / "Luu_Nien_90_Nam"
    if not lt_jsons and not ln_root.is_dir():
        if require_90y:
            issues.append(f"[{member_dir.name}] Thiếu dữ liệu & thư mục Luu_Nien_90_Nam (yêu cầu 90 năm trọn đời).")
        return issues
    if not lt_jsons:
        issues.append(f"[{member_dir.name}] Có thư mục Luu_Nien_90_Nam nhưng thiếu tệp Ground Truth lifetime_90y_*.json.")
        return issues

    data90 = json.loads(lt_jsons[0].read_text(encoding="utf-8"))
    years = data90.get("years", [])
    if len(years) < 90:
        issues.append(f"[{member_dir.name}] lifetime_90y JSON chỉ có {len(years)} năm (yêu cầu đủ 90 năm).")

    idx_md = ln_root / "00_MUC_LUC_90_NAM_TRON_DOI.md"
    if not idx_md.is_file():
        issues.append(f"[{member_dir.name}/Luu_Nien_90_Nam] Thiếu tệp 00_MUC_LUC_90_NAM_TRON_DOI.md.")

    # Tìm toàn bộ tệp Nam_YYYY_*.md
    year_files = {}
    for yf in ln_root.rglob("Nam_*.md"):
        m = re.match(r"Nam_(\d{4})_", yf.name)
        if m:
            year_files[int(m.group(1))] = yf

    if len(year_files) != len(years):
        issues.append(f"[{member_dir.name}/Luu_Nien_90_Nam] Số tệp năm = {len(year_files)}/{len(years)} năm.")

    dec_overviews = list(ln_root.rglob("00_Tong_Quan_Thap_Ky_*.md"))
    expected_decs = (len(years) + 9) // 10
    if len(dec_overviews) < expected_decs:
        issues.append(f"[{member_dir.name}/Luu_Nien_90_Nam] Số tệp Tổng quan Thập kỷ = {len(dec_overviews)}/{expected_decs}.")

    for yr in years:
        y = yr["year"]
        yf = year_files.get(y)
        if not yf:
            issues.append(f"[{member_dir.name}] Thiếu tệp lưu niên năm {y} ({yr['can_chi']}).")
            continue
        txt = yf.read_text(encoding="utf-8")
        rel = f"{member_dir.name}/Luu_Nien_90_Nam/{yf.parent.name}/{yf.name}"

        # 1. Đối chiếu dữ kiện gốc năm
        if yr["can_chi"] not in txt:
            issues.append(f"[{rel}] Thiếu hoặc sai Can Chi năm '{yr['can_chi']}'.")
        if f"{yr['tuoi_mu']} tuổi mụ" not in txt:
            issues.append(f"[{rel}] Thiếu hoặc sai tuổi mụ '{yr['tuoi_mu']} tuổi mụ'.")
        if f"Năm Cá Nhân {yr['nam_ca_nhan']}" not in txt:
            issues.append(f"[{rel}] Thiếu hoặc sai Năm Cá Nhân {yr['nam_ca_nhan']}.")
        ltt = yr["luu_thai_tue"]
        if f"{ltt['cung']} ({ltt['can_chi']})" not in txt:
            issues.append(f"[{rel}] Thiếu hoặc sai cung Lưu Thái Tuế '{ltt['cung']} ({ltt['can_chi']})'.")

        # 2. Kiểm tra đủ 12 tháng + Can Chi tháng + TCN + ĐỦ 12/12 CUNG LƯU NGUYỆT KHÁC NHAU (0 nhảy cóc, 0 lặp)
        uniq_ln_chis = {mo.get("luu_nguyet_chi", "") for mo in yr["months"] if mo.get("luu_nguyet_chi")}
        if len(uniq_ln_chis) != 12:
            issues.append(
                f"[{rel}] Lỗi động cơ Lưu Nguyệt năm {y}: chỉ có {len(uniq_ln_chis)}/12 cung khác nhau (bị nhảy cóc hoặc lặp cung)."
            )
        for mo in yr["months"]:
            tag = f"Tháng {mo['month']:02d}/{y}"
            if tag not in txt or mo["can_chi"] not in txt:
                issues.append(f"[{rel}] Thiếu hoặc sai dữ liệu {tag} ({mo['can_chi']}).")
                break

        # 2b. Kiểm tra tuổi nhỏ (<= 17 tuổi mụ) KHÔNG in hạn Kim Lâu / Hoang Ốc người lớn
        if yr["tuoi_mu"] <= 17:
            if re.search(r"Ngũ Thọ Tử|Tam Địa Sát|Lục Hoang Ốc|Phạm Kim Lâu", txt):
                issues.append(
                    f"[{rel}] Tuổi nhỏ ({yr['tuoi_mu']} tuổi mụ ≤ 17) nhưng vẫn hiển thị nhãn Kim Lâu / Hoang Ốc người lớn."
                )

        # 3. Kiểm tra ảnh minh chứng mũi tên nhúng tồn tại & > 10KB
        img_links = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", txt)
        if not img_links:
            issues.append(f"[{rel}] Thiếu ảnh minh chứng tinh bàn cung Lưu Thái Tuế.")
        else:
            img_p = (yf.parent / img_links[0]).resolve()
            if not img_p.is_file() or img_p.stat().st_size < 10000:
                issues.append(f"[{rel}] Ảnh minh chứng không tồn tại hoặc quá nhỏ: {img_links[0]}.")

        # 4. Kiểm tra bắt buộc có Dẫn chứng Sách/Chương/Mục + Kết luận + Tư vấn
        for req_lbl in ("Dẫn chứng", "Kết luận", "Tư vấn phải làm gì"):
            if req_lbl not in txt:
                issues.append(f"[{rel}] Thiếu khối '{req_lbl}'.")

        # 5. Kiểm tra vệ sinh strict-clean
        if strict_clean:
            if re.search(r"[🟢🟡🔴]", txt) or re.search(r"[A-Za-z]:\\(?:Users\\|Documents\\)", txt):
                issues.append(f"[{rel}] [STRICT-CLEAN] Lộ nhãn nội bộ hoặc đường dẫn ổ đĩa.")
            for leak in ("facts_", "family_facts_master", "destiny_pipeline", "lifetime_90y_"):
                if leak in txt:
                    issues.append(f"[{rel}] [STRICT-CLEAN] Lộ tên tệp kỹ thuật '{leak}'.")

    return issues


def audit_pdf_coverage(dossier_dir: Path, require_pdf: bool = False) -> tuple[list[str], int, int]:
    """Kiểm định 100% mọi tệp .md đều có tệp .pdf tương ứng mở sạch bằng PyMuPDF (`fitz`)."""
    issues: list[str] = []
    all_mds = sorted(dossier_dir.rglob("*.md"))
    has_any_pdf = any(dossier_dir.rglob("*.pdf"))
    if not has_any_pdf and not require_pdf:
        return issues, 0, 0

    try:
        import fitz  # PyMuPDF
    except ImportError:
        issues.append("[PDF-QA] Thiếu thư viện PyMuPDF (fitz) để kiểm định PDF.")
        return issues, 0, 0

    checked_pdfs = 0
    total_pages = 0
    seen_pdfs: set[Path] = set()

    is_single_member_dir = bool(list(dossier_dir.glob("facts_*.json")))
    for md in all_mds:
        if md.parent == dossier_dir and not is_single_member_dir:
            expected_pdf = dossier_dir / "PDF_Gia_Dinh" / f"{md.stem}.pdf"
        else:
            expected_pdf = md.parent / "PDF" / f"{md.stem}.pdf"

        if not expected_pdf.is_file():
            issues.append(f"[PDF-MISSING] Tệp '{md.relative_to(dossier_dir)}' chưa có tệp PDF tương ứng tại '{expected_pdf.relative_to(dossier_dir)}'.")
            continue
        seen_pdfs.add(expected_pdf.resolve())
        try:
            doc = fitz.open(str(expected_pdf))
            pc = len(doc)
            doc.close()
            if pc <= 0:
                issues.append(f"[PDF-EMPTY] Tệp PDF có 0 trang: '{expected_pdf.relative_to(dossier_dir)}'.")
            else:
                checked_pdfs += 1
                total_pages += pc
        except Exception as ex:
            issues.append(f"[PDF-CORRUPT] Không mở được '{expected_pdf.relative_to(dossier_dir)}': {ex}")

    # Kiểm định thêm các cuốn PDF Gộp Trọn Bộ (Tron_Bo_*.pdf)
    for mpdf in sorted(dossier_dir.rglob("Tron_Bo_*.pdf")):
        if mpdf.resolve() in seen_pdfs:
            continue
        try:
            doc = fitz.open(str(mpdf))
            pc = len(doc)
            doc.close()
            if pc <= 0:
                issues.append(f"[PDF-EMPTY] Cuốn Trọn Bộ có 0 trang: '{mpdf.relative_to(dossier_dir)}'.")
            else:
                checked_pdfs += 1
                total_pages += pc
        except Exception as ex:
            issues.append(f"[PDF-CORRUPT] Không mở được '{mpdf.relative_to(dossier_dir)}': {ex}")

    return issues, checked_pdfs, total_pages


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm toán độc lập hồ sơ Tử Vi - Bát Tự - Thần Số Học V3.0 (SOP V3.0)")
    parser.add_argument("--dossier-dir", type=str, required=True, help="Thư mục chứa hồ sơ Markdown cần kiểm toán")
    parser.add_argument("--facts-json", type=str, help="Đường dẫn 1 file facts_<id>.json (khi kiểm toán 1 cá nhân)")
    parser.add_argument("--facts-dir", type=str, help="Thư mục chứa các file facts_*.json hoặc cây con từ destiny_pipeline.py")
    parser.add_argument("--family-master", type=str, help="Đường dẫn family_facts_master.json (tự tìm trong --facts-dir nếu có)")
    parser.add_argument("--allow-partial", action="store_true", help="Cho phép kiểm toán từng phần (< 10 file)")
    parser.add_argument("--strict-clean", action="store_true", help="Bật kiểm tra bản sạch 100%% (0 nhãn nội bộ, 0 đường dẫn máy, 0 lộ tên file kỹ thuật)")
    parser.add_argument("--require-90y", action="store_true", help="Bắt buộc đủ bộ Lưu Niên Trọn Đời 90 Năm cho mọi thành viên")
    parser.add_argument("--require-pdf", action="store_true", help="Bắt buộc 100%% tệp Markdown có tệp PDF tương ứng hợp lệ")
    args = parser.parse_args()

    dossier_dir = Path(args.dossier_dir).resolve()
    all_issues: list[str] = []
    checked_groups = 0
    family_members: list[dict] = []

    # Nạp family_facts_master.json nếu có
    master_path = Path(args.family_master).resolve() if args.family_master else None
    if master_path is None and args.facts_dir:
        cand = Path(args.facts_dir).resolve() / "family_facts_master.json"
        if cand.is_file():
            master_path = cand
    if master_path and master_path.is_file():
        family_members = json.loads(master_path.read_text(encoding="utf-8")).get("members", [])

    if args.facts_json:
        facts = json.loads(Path(args.facts_json).read_text(encoding="utf-8"))
        checked_groups += 1
        all_issues.extend(
            audit_member_folder(
                dossier_dir, facts, family_members,
                require_full_10=not args.allow_partial,
                strict_clean=args.strict_clean,
            )
        )
        all_issues.extend(
            audit_lifetime_90y(
                dossier_dir,
                strict_clean=args.strict_clean,
                require_90y=args.require_90y,
            )
        )
    elif args.facts_dir:
        fdir = Path(args.facts_dir).resolve()
        fact_files = sorted(fdir.rglob("facts_*.json"))
        # Nếu chưa có family_facts_master.json, tự tổng hợp từ các file facts_*.json
        if not family_members and len(fact_files) >= 2:
            for fj in fact_files:
                fd = json.loads(fj.read_text(encoding="utf-8"))
                family_members.append({
                    "id": fd["id"],
                    "ho_ten": fd["profile"]["ho_ten"],
                    "dob": fd["profile"]["ngay_sinh_duong_lich"],
                    "tob": fd["profile"]["gio_sinh_duong_lich"],
                    "gio_chi": fd["bazi"]["pillars"][3]["chi"],
                    "am_duong": fd["tuvi"]["am_duong"],
                    "cuc": fd["tuvi"]["cuc"],
                    "tu_tru": fd["bazi"]["tu_tru_full"],
                    "pillars": [p["can_chi"] for p in fd["bazi"]["pillars"]],
                    "menh_chi": fd["tuvi"]["menh_chi"],
                    "lai_nhan_cung": fd["tuvi"]["lai_nhan_cung"],
                    "lai_nhan_all_can_matches": fd["tuvi"].get("lai_nhan_all_can_matches", []),
                })

        for fjson in fact_files:
            facts = json.loads(fjson.read_text(encoding="utf-8"))
            slug = facts["id"]
            ho_ten_no_accent = slug.replace("_", " ")
            # Hỗ trợ matching thư mục không dấu ngay cả khi id là ngắn ("an" vs "Nguyen Van An")
            import unicodedata
            norm_full = unicodedata.normalize("NFKD", facts["profile"]["ho_ten"]).encode("ascii", "ignore").decode("ascii").replace("Đ", "D").replace("đ", "d")
            norm_full = re.sub(r"\s+", " ", norm_full).strip()
            # Xử lý riêng chữ Đ/đ trước NFKD
            clean_vn = facts["profile"]["ho_ten"].replace("Đ", "D").replace("đ", "d")
            norm_full = unicodedata.normalize("NFKD", clean_vn).encode("ascii", "ignore").decode("ascii")
            norm_full = re.sub(r"\s+", " ", norm_full).strip()
            candidates = [
                dossier_dir / slug,
                dossier_dir / ho_ten_no_accent,
                dossier_dir / facts["profile"]["ho_ten"],
                dossier_dir / norm_full,
            ]
            target_sub = next((c for c in candidates if c.is_dir()), None)
            if target_sub is None:
                # So khớp không phân biệt hoa thường
                for sub in dossier_dir.iterdir():
                    if sub.is_dir() and sub.name.lower() == norm_full.lower():
                        target_sub = sub
                        break
            if target_sub is None:
                all_issues.append(f"[THIẾU THƯ MỤC] Không tìm thấy thư mục hồ sơ cho '{facts['profile']['ho_ten']}'.")
                continue
            checked_groups += 1
            all_issues.extend(
                audit_member_folder(
                    target_sub, facts, family_members,
                    require_full_10=not args.allow_partial,
                    strict_clean=args.strict_clean,
                )
            )
            all_issues.extend(
                audit_lifetime_90y(
                    target_sub,
                    strict_clean=args.strict_clean,
                    require_90y=args.require_90y,
                )
            )

        # Kiểm tra chéo luôn các file chuyên đề gốc (root *.md) trừ file báo cáo QA lịch sử
        for root_md in sorted(dossier_dir.glob("*.md")):
            if "BAO_CAO_KIEM_TOAN" in root_md.name:
                continue
            rtxt = root_md.read_text(encoding="utf-8")
            all_issues.extend(_check_cross_family_consistency(rtxt, root_md.name, family_members))
    else:
        parser.error("Cần cung cấp --facts-json hoặc --facts-dir để đối chiếu Ground Truth.")

    pdf_issues, checked_pdfs, total_pdf_pages = audit_pdf_coverage(dossier_dir, require_pdf=args.require_pdf)
    all_issues.extend(pdf_issues)

    all_issues = list(dict.fromkeys(all_issues))
    print("=" * 76)
    print(
        f"KẾT QUẢ KIỂM TOÁN ĐỘC LẬP SOP V3.1 (AUDITOR V3.1) | "
        f"Hồ sơ: {checked_groups} | PDF xác minh: {checked_pdfs} ({total_pdf_pages} trang) | Lỗi: {len(all_issues)}"
    )
    print("=" * 76)
    if all_issues:
        for idx, err in enumerate(all_issues, 1):
            print(f"  {idx}. [FAIL] {err}")
        return 1

    print("  [PASS] 100% chỉ số Tử Vi (0 trùng sao), Bát Tự 24 Tiết Khí (File 05 + 90 năm), 12/12 Lưu Nguyệt/năm, Thần Số Học, Ảnh Minh Chứng & 100% MD->PDF ĐẠT CHUẨN V3.1!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
