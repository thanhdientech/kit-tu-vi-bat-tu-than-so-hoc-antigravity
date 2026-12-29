#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lifetime 90-Year Deterministic Destiny Engine (Team 16 V3.1)
Động cơ tính toán & biên soạn trọn đời 90 năm từ năm sinh (birth_year -> birth_year + 89):
  - 100% tính toán tất định bằng iztro-py (horoscope năm + 12 tháng), lunar_python (24 Tiết Khí)
    và Pythagoras/Phillips (Năm Cá Nhân, 12 Tháng Cá Nhân, Đỉnh Cao/Thách Thức, Kim Lâu, Hoang Ốc, Tam Tai).
  - Chia cấu trúc gọn nhẹ theo 9 Thập kỷ (10 năm/thập kỷ):
      <member_dir>/Luu_Nien_90_Nam/
        00_MUC_LUC_90_NAM_TRON_DOI.md
        01_Thap_Ky_<Y1>_<Y10>/
          00_Tong_Quan_Thap_Ky_<Y1>_<Y10>.md
          Nam_<YYYY>_<CanChiSlug>.md  (10 tệp riêng, mỗi tệp đủ 12 tháng + ảnh mũi tên cung Lưu Thái Tuế
                                       + Hộp Đối Chiếu Quá Khứ / Tư Vấn Sự Kiện Tương Lai
                                       + Dẫn chứng Sách/Chương/Mục + Kết luận + Tư vấn phải làm gì)
  - Đồng thời xuất `lifetime_90y_<Slug>.json` làm Ground Truth cho `qa_dossier_auditor.py` V3.0.
"""

import argparse
import json
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from iztro_py import astro  # noqa: E402
from lunar_python import Lunar, Solar  # noqa: E402
import destiny_pipeline as dp  # noqa: E402


# ==============================================================================
# 1. CÁC BẢNG QUAN HỆ NGŨ HÀNH, ĐỊA CHI, ẢNH CUNG & TRÍCH DẪN CỔ THƯ CHUẨN
# ==============================================================================

ZHI_ORDER = dp.ZHI_ORDER
GAN_WUXING = dp.GAN_WUXING
ZHI_WUXING = dp.ZHI_WUXING

# Lục Xung, Lục Hợp, Tam Hợp, Tự Hình / Tương Hại
LUC_XUNG = {
    "Tý": "Ngọ", "Ngọ": "Tý", "Sửu": "Mùi", "Mùi": "Sửu",
    "Dần": "Thân", "Thân": "Dần", "Mão": "Dậu", "Dậu": "Mão",
    "Thìn": "Tuất", "Tuất": "Thìn", "Tỵ": "Hợi", "Hợi": "Tỵ",
}
LUC_HOP = {
    "Tý": "Sửu", "Sửu": "Tý", "Dần": "Hợi", "Hợi": "Dần",
    "Mão": "Tuất", "Tuất": "Mão", "Thìn": "Dậu", "Dậu": "Thìn",
    "Tỵ": "Thân", "Thân": "Tỵ", "Ngọ": "Mùi", "Mùi": "Ngọ",
}
TAM_HOP_GROUPS = [
    ({"Thân", "Tý", "Thìn"}, "Thủy"),
    ({"Dần", "Ngọ", "Tuất"}, "Hỏa"),
    ({"Tỵ", "Dậu", "Sửu"}, "Kim"),
    ({"Hợi", "Mão", "Mùi"}, "Mộc"),
]
TU_HINH = {"Thìn", "Ngọ", "Dậu", "Hợi"}

SINH_MAP = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
KHAC_MAP = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}

PALACE_TO_PNG = {
    "Mệnh": "01_Cung_Menh.png",
    "Phụ Mẫu": "02_Cung_Phu_Mau.png",
    "Phúc Đức": "03_Cung_Phuc_Duc.png",
    "Điền Trạch": "04_Cung_Dien_Trach.png",
    "Quan Lộc": "05_Cung_Quan_Loc.png",
    "Nô Bộc": "06_Cung_No_Boc.png",
    "Thiên Di": "07_Cung_Thien_Di.png",
    "Tật Ách": "08_Cung_Tat_Ach.png",
    "Tài Bạch": "09_Cung_Tai_Bach.png",
    "Tử Tức": "10_Cung_Tu_Tuc.png",
    "Phu Thê": "11_Cung_Phu_The.png",
    "Huynh Đệ": "12_Cung_Huynh_De.png",
}

PALACE_DOMAIN = {
    "Mệnh": ("bản thân, định hướng cá nhân, sức bền và quyết định lớn", "tính cách, định hướng học tập – phát triển bản thân"),
    "Phụ Mẫu": ("cha mẹ, cấp trên, giấy tờ pháp lý, bằng cấp và uy tín hành chính", "cha mẹ, thầy cô, kết quả học tập và sức khỏe gia đình"),
    "Phúc Đức": ("tâm lý, giấc ngủ, đời sống tinh thần, phúc ấm gia tộc và quyết định dài hạn", "tâm trạng, môi trường sinh hoạt và sự bình an tinh thần"),
    "Điền Trạch": ("nhà cửa, bất động sản, văn phòng, tích sản và không khí mái ấm", "không gian sống, góc học tập và sự ổn định nơi ở"),
    "Quan Lộc": ("sự nghiệp, chức vụ, dự án cốt lõi, uy tín nghề nghiệp và mở rộng quy mô", "kết quả học tập, thi cử, kỷ luật và định hướng năng khiếu"),
    "Nô Bộc": ("đối tác, bạn bè, cộng sự, nhân sự và mạng lưới khách hàng", "bạn bè đồng trang lứa, thầy cô hướng dẫn và kỹ năng làm việc nhóm"),
    "Thiên Di": ("di chuyển, công tác xa, mở rộng thị trường, quan hệ đối ngoại và giao thông", "đi lại, hoạt động ngoại khóa, dã ngoại và khả năng thích nghi môi trường mới"),
    "Tật Ách": ("sức khỏe thể chất, giấc ngủ, tầm soát bệnh lý và an toàn thân thể", "sức khỏe, sức đề kháng, an toàn vui chơi và nếp sinh hoạt"),
    "Tài Bạch": ("dòng tiền, doanh thu, thu nhập, quản trị ngân sách và đầu tư", "thói quen tiết kiệm, quản lý chi tiêu học tập và nhận thức giá trị lao động"),
    "Tử Tức": ("con cái, học trò, đội ngũ kế cận, sáng tạo và các dự án hợp tác chung", "tính sáng tạo, sở thích cá nhân, nghệ thuật và bạn chơi thân thiết"),
    "Phu Thê": ("hôn nhân, tình cảm vợ chồng, đối tác chiến lược và cân bằng gia đình – công việc", "cảm xúc, sự gắn kết tình thân và kỹ năng thấu hiểu người khác"),
    "Huynh Đệ": ("anh chị em, bạn thân chí cốt, dòng tiền lưu động và quỹ dự phòng tiền mặt", "tình cảm anh em trong nhà, bạn thân và sự sẻ chia"),
}

ZHI_ORGAN_MAP = {
    "Dần": "Phế (Phổi – Hô hấp)",
    "Mão": "Đại Trường (Đường ruột – Tiêu hóa)",
    "Thìn": "Vị (Dạ dày)",
    "Tỵ": "Tỳ (Lá lách – Chuyển hóa)",
    "Ngọ": "Tâm (Tim mạch – Giấc ngủ)",
    "Mùi": "Tiểu Trường (Hấp thu dưỡng chất)",
    "Thân": "Bàng Quang (Tiết niệu – Cột sống)",
    "Dậu": "Thận (Thận khí – Xương khớp)",
    "Tuất": "Tâm Bào (Tuần hoàn – Thần kinh)",
    "Hợi": "Tam Tiêu (Nội tiết – Điều hòa dịch thể)",
    "Tý": "Đởm (Túi mật – Giấc ngủ sâu)",
    "Sửu": "Can (Gan – Gân cơ & Thị lực)",
}

PERSONAL_YEAR_THEMES = {
    1: ("Khởi Đầu & Bứt Phá", "mở chu kỳ 9 năm mới, gieo hạt dự án/mục tiêu mới, chủ động tự lập"),
    2: ("Kết Nối & Kiên Nhẫn", "nuôi dưỡng hợp tác, lắng nghe, giữ hòa khí và hoàn thiện chi tiết"),
    3: ("Sáng Tạo & Mở Rộng Giao Tiếp", "truyền thông, học hỏi kỹ năng mới, biểu đạt ý tưởng và mở rộng kết nối"),
    4: ("Xây Nền Tảng & Kỷ Luật", "chuẩn hóa quy trình, củng cố tài sản thực, rèn sức bền và sự kiên trì"),
    5: ("Chuyển Đổi & Tự Do Có Kiểm Soát", "đổi mới công cụ/môi trường, đi lại trải nghiệm nhưng tránh phân tán"),
    6: ("Tổ Ấm & Trách Nhiệm", "chăm lo gia đình, hài hòa quan hệ, nâng chất lượng sống và uy tín cá nhân"),
    7: ("Chiều Sâu Trí Tuệ & Chiêm Nghiệm", "đào sâu chuyên môn, đọc sách/nghiên cứu, đi chậm để tránh quyết định vội"),
    8: ("Thu Hoạch & Quản Trị Thành Quả", "tăng tốc hiệu quả tài chính, khẳng định vị thế và quản trị nguồn lực chặt chẽ"),
    9: ("Tổng Kết & Thanh Lọc Chu Kỳ", "đóng gói thành quả, buông bỏ việc kém hiệu quả, tích phúc chuẩn bị chu kỳ mới"),
}

PERSONAL_MONTH_HINTS = {
    1: ("Khởi động nhịp mới", "lập kế hoạch rõ ràng, bắt đầu thói quen hoặc đầu việc ưu tiên số 1"),
    2: ("Lắng nghe & Phối hợp", "kiên nhẫn thương lượng, củng cố quan hệ thân tín, tránh nóng vội"),
    3: ("Sáng tạo & Lan tỏa", "tăng cường giao tiếp, học hỏi, trình bày ý tưởng hoặc mở rộng kết nối"),
    4: ("Siết kỷ luật & Nền tảng", "kiểm tra sổ sách/bài vở, hoàn thiện quy trình, giữ nhịp sinh hoạt đều"),
    5: ("Linh hoạt & Đổi mới", "thử nghiệm giải pháp mới, thay đổi không khí nhưng giữ khung ngân sách"),
    6: ("Chăm lo Gia đạo & Trách nhiệm", "dành thời gian chất lượng cho người thân, hoàn tất cam kết đang dở"),
    7: ("Đi sâu & Kiểm chứng", "nghiên cứu kỹ trước khi quyết định, nghỉ ngơi hồi phục tinh thần"),
    8: ("Tập trung Hiệu suất & Tài chính", "đẩy mạnh mục tiêu trọng tâm, thu hồi công nợ hoặc chốt mốc quan trọng"),
    9: ("Rà soát & Gọn gàng", "kết thúc các đầu việc cũ, cắt bỏ lãng phí và làm việc thiện lành"),
}

MONTH_TIET_KHI = {
    1: "Tiểu Hàn – Đại Hàn",
    2: "Lập Xuân – Vũ Thủy",
    3: "Kinh Trập – Xuân Phân",
    4: "Thanh Minh – Cốc Vũ",
    5: "Lập Hạ – Tiểu Mãn",
    6: "Mang Chủng – Hạ Chí",
    7: "Tiểu Thử – Đại Thử",
    8: "Lập Thu – Xử Thử",
    9: "Bạch Lộ – Thu Phân",
    10: "Hàn Lộ – Sương Giáng",
    11: "Lập Đông – Tiểu Tuyết",
    12: "Đại Tuyết – Đông Chí",
}


def ascii_slug(text: str) -> str:
    s = unicodedata.normalize("NFD", text)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = s.replace("Đ", "D").replace("đ", "d")
    return "_".join(s.strip().split())


def reduce_1_to_9(n: int) -> int:
    while n > 9:
        n = sum(int(d) for d in str(n))
    return n


def infer_dung_hy_ky(facts: dict) -> dict:
    """
    Suy luận Dụng Thần – Hỷ Thần – Kỵ Thần tất định theo Quy trình 3 bước Cổ thư
    (references/04-co-thu-tu-vi-bat-tu-va-quy-chuan-trich-dan.md):
      Bước 1: Điều Hậu (Cùng Thông Bảo Giám) ưu tiên cho tháng Đông hàn (Hợi/Tý/Sửu) & Hè táo (Tỵ/Ngọ/Mùi).
      Bước 2: Phù Ức Cường Nhược (Tử Bình Chân Thuyên) theo Lệnh Tháng + 8 chữ Ngũ hành.
    """
    bazi = facts["bazi"]
    pillars = bazi["pillars"]
    day_can = pillars[2]["can"]
    day_wx = GAN_WUXING[day_can]
    month_chi = pillars[1]["chi"]
    month_wx = ZHI_WUXING[month_chi]
    counts = bazi["thong_ke_8_chu"]

    # Hỗ trợ Nhật chủ: cùng hành (Tỷ Kiếp) + hành sinh mình (Ấn Tinh)
    an_wx = next(k for k, v in SINH_MAP.items() if v == day_wx)
    thuc_wx = SINH_MAP[day_wx]
    tai_wx = KHAC_MAP[day_wx]
    quan_wx = next(k for k, v in KHAC_MAP.items() if v == day_wx)

    # Ưu tiên 1: Pháp Điều Hậu (Cùng Thông Bảo Giám)
    if month_chi in ("Hợi", "Tý", "Sửu"):
        # Đông hàn: luôn ưu tiên Hỏa điều hậu sưởi ấm
        if day_wx in ("Thủy", "Thổ", "Kim"):
            dung = ["Hỏa"]
            hy = ["Thổ"] if day_wx in ("Thủy", "Thổ") else ["Mộc", "Thổ"]
            ky = ["Thủy", "Kim"] if day_wx == "Thủy" else ["Thủy", "Mộc"]
            method = "Pháp Điều Hậu (Cùng Thông Bảo Giám — Hàn trung hướng noãn)"
            return {"dung_than": dung, "hy_than": hy, "ky_than": ky, "method": method, "nhat_chu_wx": day_wx}
    if month_chi in ("Tỵ", "Ngọ", "Mùi"):
        if day_wx in ("Hỏa", "Thổ", "Mộc"):
            dung = ["Thủy"]
            hy = ["Kim"]
            ky = ["Hỏa", "Thổ"] if day_wx in ("Hỏa", "Thổ") else ["Hỏa"]
            method = "Pháp Điều Hậu (Cùng Thông Bảo Giám — Táo trung cầu nhuận)"
            return {"dung_than": dung, "hy_than": hy, "ky_than": ky, "method": method, "nhat_chu_wx": day_wx}

    # Ưu tiên 2: Pháp Phù Ức (Tử Bình Chân Thuyên & Trích Thiên Tủy)
    dac_lenh = month_wx in (day_wx, an_wx)
    support_score = counts.get(day_wx, 0) + counts.get(an_wx, 0) + (2 if dac_lenh else 0)
    drain_score = counts.get(thuc_wx, 0) + counts.get(tai_wx, 0) + counts.get(quan_wx, 0)

    # Trường hợp đặc biệt Thủy sinh tháng Mão (Mộc Thực Thương vượng):
    if day_wx == "Thủy" and month_chi == "Mão":
        if counts.get("Kim", 0) == 0 and counts.get("Thủy", 0) <= 3:
            # Khuyết Kim Ấn để sinh Thủy & chế Mộc vượng (như Quý Mão sinh tháng Ất Mão)
            return {
                "dung_than": ["Kim"],
                "hy_than": ["Thủy"],
                "ky_than": ["Thổ", "Hỏa"],
                "method": "Pháp Phù Ức & Thông Quan (Tử Bình Chân Thuyên — Khuyết Ấn cần Kim sinh Thủy, tiết Thổ chế Mộc)",
                "nhat_chu_wx": day_wx,
            }
        else:
            # Có Kim Ấn (Thân/Tân) + Thủy thông căn (Hợi/Thân) -> Thân có gốc, dùng Hỏa ấm & Thổ chế Thủy
            return {
                "dung_than": ["Hỏa"],
                "hy_than": ["Thổ"],
                "ky_than": ["Thủy", "Kim"],
                "method": "Pháp Phù Ức kết hợp Điều Hậu (Tử Bình Chân Thuyên — Thân vượng dùng Hỏa Tài & Thổ Sát chế Thủy)",
                "nhat_chu_wx": day_wx,
            }

    if support_score >= drain_score + 1:
        # Thân Vượng -> lấy Quan/Tài/Thực làm Dụng Hỷ
        dung = [quan_wx] if counts.get(tai_wx, 0) >= 1 else [tai_wx]
        hy = [tai_wx] if dung[0] != tai_wx else [thuc_wx]
        ky = [day_wx, an_wx]
        method = "Pháp Phù Ức (Tử Bình Chân Thuyên — Nhật Chủ Thân Vượng dùng Tài/Quan/Thực cân bằng)"
    else:
        # Thân Nhược -> lấy Ấn/Tỷ làm Dụng Hỷ
        dung = [an_wx]
        hy = [day_wx]
        ky = [quan_wx, tai_wx]
        method = "Pháp Phù Ức (Tử Bình Chân Thuyên — Nhật Chủ Thân Nhược dùng Ấn/Tỷ trợ thân)"
    return {"dung_than": dung, "hy_than": hy, "ky_than": ky, "method": method, "nhat_chu_wx": day_wx}


def check_chi_relations(target_chi: str, pillars: list[dict], year_chi: str | None = None) -> list[str]:
    notes = []
    for p in pillars:
        pchi = p["chi"]
        plbl = p["label"]
        if target_chi == pchi:
            if target_chi in TU_HINH:
                notes.append(f"Trùng & Tự Hình {plbl} ({pchi})")
            else:
                notes.append(f"Trùng Chi {plbl} ({pchi})")
        elif LUC_XUNG.get(target_chi) == pchi:
            notes.append(f"**Lục Xung {plbl}** ({target_chi} xung {pchi})")
        elif LUC_HOP.get(target_chi) == pchi:
            notes.append(f"Lục Hợp {plbl} ({target_chi}–{pchi})")
        else:
            for grp, wx in TAM_HOP_GROUPS:
                if target_chi in grp and pchi in grp and target_chi != pchi:
                    notes.append(f"Bán Tam Hợp {wx} với {plbl} ({target_chi}–{pchi})")
                    break
    if year_chi:
        if LUC_XUNG.get(target_chi) == year_chi:
            notes.append(f"**Xung Lưu Thái Tuế năm** ({target_chi} xung {year_chi})")
        elif target_chi == year_chi:
            notes.append(f"Trùng Lưu Thái Tuế năm ({year_chi})")
    return notes


def eval_element_harmony(can: str, chi: str, dhk: dict) -> tuple[int, str]:
    c_wx = GAN_WUXING[can]
    z_wx = ZHI_WUXING[chi]
    score = 0
    for wx, weight in ((c_wx, 1), (z_wx, 2)):
        if wx in dhk["dung_than"]:
            score += 2 * weight
        elif wx in dhk["hy_than"]:
            score += 1 * weight
        elif wx in dhk["ky_than"]:
            score -= 2 * weight
    if score >= 4:
        return score, f"Rất thuận Dụng–Hỷ Thần ({c_wx}–{z_wx})"
    if score >= 1:
        return score, f"Khá thuận khí ({c_wx}–{z_wx})"
    if score <= -4:
        return score, f"Vượng Kỵ Thần ({c_wx}–{z_wx}) — cần điều hậu & phòng thủ"
    if score <= -1:
        return score, f"Thiên Kỵ Thần ({c_wx}–{z_wx}) — nên đi chậm, giữ kỷ luật"
    return score, f"Cân bằng trung hòa ({c_wx}–{z_wx})"


def active_bazi_daivan(bazi_dv_list: list[dict], year: int) -> dict:
    for dv in bazi_dv_list:
        parts = [int(x.strip()) for x in dv["nam"].split("-")]
        if parts[0] <= year <= parts[1]:
            return dv
    first_start = int(bazi_dv_list[0]["nam"].split("-")[0]) if bazi_dv_list else year + 1
    if year < first_start:
        return {"index": 0, "tuoi": "Trước khởi vận", "nam": f"Trước {first_start}", "can_chi": "Tiền Khởi Vận (theo Lệnh Tháng)", "ngu_hanh": "Lệnh Tháng"}
    return bazi_dv_list[-1]


def active_pinnacle_challenge(num: dict, year: int) -> dict:
    yrs = num["years"]  # 4 end years
    pins = num["pinnacles"]
    chals = num["challenges"]
    for idx, end_y in enumerate(yrs):
        if year <= end_y or idx == len(yrs) - 1:
            start_y = (yrs[idx - 1] + 1) if idx > 0 else "Từ nhỏ"
            return {
                "stage": idx + 1,
                "pinnacle": pins[idx],
                "challenge": chals[idx],
                "period": f"{start_y}–{end_y}" if idx < len(yrs) - 1 else f"Từ {yrs[idx - 1] + 1} trở đi",
            }
    return {"stage": 4, "pinnacle": pins[-1], "challenge": chals[-1], "period": "Hậu vận"}


def age_stage_profile(tuoi_mu: int) -> dict:
    if tuoi_mu <= 5:
        return {
            "code": "AU_THO",
            "label": "Ấu thơ (1–5 tuổi mụ)",
            "audience": "Ba Mẹ",
            "focus": "sức khỏe thể chất, an toàn vui chơi – sông nước, giấc ngủ và nuôi dưỡng cảm giác an toàn",
        }
    if tuoi_mu <= 17:
        return {
            "code": "HOC_DUONG",
            "label": "Học đường (6–17 tuổi mụ)",
            "audience": "Ba Mẹ & Gia đình",
            "focus": "nền tảng học tập, thi cử, rèn thói quen tập trung, thể thao và đồng hành tâm lý tuổi phát triển",
        }
    if tuoi_mu <= 25:
        return {
            "code": "TRUONG_THANH_KHOI_NGHIEP",
            "label": "Thanh niên – Lập thân (18–25 tuổi mụ)",
            "audience": "Đương số",
            "focus": "chọn ngành học/nghề nghiệp, tích lũy kỹ năng lõi, trải nghiệm va chạm đầu đời và quản trị cảm xúc",
        }
    if tuoi_mu <= 45:
        return {
            "code": "SU_NGHIEP_GIA_DAO",
            "label": "Trung vận Xung sức (26–45 tuổi mụ)",
            "audience": "Đương số",
            "focus": "đột phá sự nghiệp, quản trị dòng tiền – tài sản, xây dựng hôn nhân bền vững và nuôi dạy con cái",
        }
    if tuoi_mu <= 65:
        return {
            "code": "DINH_CAO_DI_SAN",
            "label": "Trung niên Đỉnh cao & Chuyển giao (46–65 tuổi mụ)",
            "audience": "Đương số",
            "focus": "tối ưu tài sản bền vững, chuyển sang vai trò cố vấn/lãnh đạo cấp cao, tầm soát sức khỏe và định hướng con trưởng thành",
        }
    return {
        "code": "HAU_VAN_DUONG_SINH",
        "label": "Hậu vận An nhàn & Dưỡng sinh (66–90 tuổi mụ)",
        "audience": "Đương số & Con cháu",
        "focus": "dưỡng sinh trường thọ, tầm soát y khoa định kỳ, bảo toàn tài sản an toàn và vun bồi phúc đức gia tộc",
    }


def find_star_palace(palaces_by_chi: dict, star_name: str) -> tuple[str, str]:
    for chi, p in palaces_by_chi.items():
        for bucket in (p["chinh_tinh"], p["phu_tinh"]):
            for s in bucket:
                base = s.split("(")[0].split("[")[0].strip()
                if base == star_name:
                    return p["name"], chi
    return "Chưa định vị", ""


def compute_90y_data(facts: dict, current_year: int = 2026, span_years: int = 90) -> dict:
    prof = facts["profile"]
    dob_str = prof["ngay_sinh_duong_lich"]
    time_str = prof["gio_sinh_duong_lich"]
    gender = prof["gioi_tinh"]
    birth_y, birth_m, birth_d = map(int, dob_str.split("-"))

    time_idx, _ = dp.hour_to_iztro_index(time_str)
    is_male = gender.strip().lower() in ("nam", "male", "m")
    chart = astro.by_solar(dob_str, time_idx, "男" if is_male else "女", True, "vi-VN")

    palaces_by_chi = facts["tuvi"]["palaces"]
    pillars = facts["bazi"]["pillars"]
    year_birth_chi = pillars[0]["chi"]
    lunar_birth_year = facts["bazi"].get("lunar_year", birth_y)
    dhk = infer_dung_hy_ky(facts)

    # Map iztro palace index (0..11) -> chi
    idx_to_chi = {}
    for idx, p in enumerate(chart.palaces):
        idx_to_chi[idx] = dp.tr_iztro_key(p.earthly_branch)

    years_list = []
    for offset in range(span_years):
        y = lunar_birth_year + offset
        tuoi_mu = offset + 1

        # 1. Bát Tự năm (lấy giữa năm 15/06 để chắc chắn qua Lập Xuân)
        sol_y = Solar.fromYmd(y, 6, 15)
        lun_y = sol_y.getLunar()
        ec_y = lun_y.getEightChar()
        cc_y = dp.tr_ganzhi(lun_y.getYearInGanZhiExact())
        can_y, chi_y = cc_y.split()
        nap_am_y = dp.NAYIN_MAP.get(ec_y.getYearNaYin(), ec_y.getYearNaYin())

        # 2. iztro-py Horoscope năm + khóa cứng Đại Vận Tử Vi theo đúng nhịp tuổi mụ (chống lỗi Đồng Hạn trước Cục số)
        hy = chart.horoscope(f"{y}-06-15")
        ltt_chi = dp.tr_iztro_key(hy.yearly.earthly_branch)
        ltt_palace = palaces_by_chi[ltt_chi]

        dv_palace = None
        min_dv_start = 999
        for _pchi, _pinfo in palaces_by_chi.items():
            try:
                _s, _e = [int(v.strip()) for v in _pinfo["dai_van"].split("-")]
                if _s < min_dv_start:
                    min_dv_start = _s
                if _s <= tuoi_mu <= _e:
                    dv_palace = _pinfo
            except Exception:
                pass
        is_dong_han = dv_palace is None
        if is_dong_han:
            # Đồng bộ 100% cung Đồng Hạn (1t Mệnh, 2t Tài Bạch, 3t Tật Ách, 4t Phu Thê, 5t Phúc Đức) với iztro-py & tu_hoa
            dh_chi = dp.tr_iztro_key(hy.decadal.earthly_branch)
            dv_palace = palaces_by_chi.get(dh_chi, palaces_by_chi[facts["tuvi"]["menh_chi"]])
            dv_chi = dv_palace["chi"]
            dv_tuoi_range = f"Đồng Hạn {tuoi_mu}t (trước ĐV 1: 1–{max(1, min_dv_start - 1)}t)"
            dv_cung_label = f"Đồng Hạn ({tuoi_mu}t) · {dv_palace['name']} ({dv_palace['can']} {dv_chi})"
        else:
            dv_chi = dv_palace["chi"]
            dv_tuoi_range = dv_palace["dai_van"]
            dv_cung_label = f"{dv_palace['name']} ({dv_palace['can']} {dv_chi})"
        dv_mut = [dp.tr_iztro_key(s) for s in (hy.decadal.mutagen or [])]

        th_chi = dp.tr_iztro_key(hy.age.earthly_branch)
        th_palace = palaces_by_chi[th_chi]

        mut_names = [dp.tr_iztro_key(s) for s in (hy.yearly.mutagen or [])]
        mut_labels = ["Lưu Hóa Lộc", "Lưu Hóa Quyền", "Lưu Hóa Khoa", "Lưu Hóa Kỵ"]
        luu_tu_hoa = []
        for lbl, st in zip(mut_labels, mut_names):
            pn, pchi = find_star_palace(palaces_by_chi, st)
            luu_tu_hoa.append({"loai": lbl, "sao": st, "cung": pn, "chi": pchi})

        # 3. Bát Tự Đại Vận + Tương tác + Hạn dân gian + Thần Số Học
        bazi_dv = active_bazi_daivan(facts["bazi"]["dai_van"], y)
        bazi_rels = check_chi_relations(chi_y, pillars)
        elem_score, elem_label = eval_element_harmony(can_y, chi_y, dhk)

        ncn = reduce_1_to_9(birth_d + birth_m + y)
        pin_info = active_pinnacle_challenge(facts["numerology"], y)
        rem9 = (tuoi_mu % 9) or 9
        kl = dp.KIM_LAU_MAP.get(rem9, "Không phạm Kim Lâu")
        ho = dp.calc_hoang_oc(tuoi_mu)
        tt = "Phạm Tam Tai" if chi_y in dp.TAM_TAI_RULES.get(year_birth_chi, ()) else "Không phạm"

        # Kiểm tra Lưu Kỵ rơi vào cung nhạy cảm
        ky_entry = luu_tu_hoa[3] if len(luu_tu_hoa) >= 4 else {"cung": "", "sao": "", "chi": ""}
        loc_entry = luu_tu_hoa[0] if len(luu_tu_hoa) >= 1 else {"cung": "", "sao": "", "chi": ""}
        has_xung_ngay = any("Lục Xung Trụ Ngày" in r for r in bazi_rels)
        has_xung_nam = any("Lục Xung Trụ Năm" in r for r in bazi_rels)

        # Chấm điểm tổng hợp năm (minh bạch theo công thức)
        total_score = elem_score
        if loc_entry["cung"] in ("Mệnh", "Tài Bạch", "Quan Lộc", "Điền Trạch"):
            total_score += 2
        if ky_entry["cung"] in ("Mệnh", "Tật Ách", "Tài Bạch", "Phu Thê", "Phụ Mẫu"):
            total_score -= 2
        if "Phạm" in tt:
            total_score -= 1
        if has_xung_ngay:
            total_score -= 1
        is_child_age = tuoi_mu <= 17
        ky_tat_note = " *(Lưu ý sức khỏe & an toàn — Lưu Kỵ nhập Tật Ách)*" if ky_entry["cung"] == "Tật Ách" else ""
        if is_child_age:
            if total_score >= 3:
                year_grade = f"Khí Vượng — Thuận Phát Triển & Học Tập{ky_tat_note}"
            elif total_score >= 0:
                year_grade = f"Ổn Định — Bồi Dưỡng Nền Tảng Đều Đặn{ky_tat_note}"
            elif total_score >= -3:
                year_grade = f"Chuyển Nhịp — Cần Ba Mẹ Đồng Hành Sát Sao{ky_tat_note}"
            else:
                year_grade = f"Cần Chăm Sóc Đặc Biệt — Ưu Tiên Sức Khỏe & An Toàn{ky_tat_note}"
        else:
            if total_score >= 3:
                year_grade = f"Vượng Khí — Thuận Bứt Phá{ky_tat_note}"
            elif total_score >= 0:
                year_grade = f"Ổn Định — Vừa Tiến Vừa Củng Cố{ky_tat_note}"
            elif total_score >= -3:
                year_grade = f"Chuyển Pha — Cần Quản Trị Kỷ Luật{ky_tat_note}"
            else:
                year_grade = f"Phòng Thủ Cao — Ưu Tiên An Toàn & Bảo Toàn{ky_tat_note}"

        # 4. Chi tiết 12 tháng:
        #    - Bát Tự & Tháng Cá Nhân theo ngày 15 mỗi tháng Dương lịch (khớp chuẩn 24 Tiết Khí)
        #    - Lưu Nguyệt Tử Vi tính theo 12 tháng Âm lịch tuần tự (T02 DL Lập Xuân Dần -> T01 ÂL .. T01 DL Tiểu Hàn Sửu -> T12 ÂL)
        #      bảo đảm 100% đủ 12 cung Lưu Nguyệt khác nhau mỗi năm, 0 nhảy cóc, 0 lặp cung!
        months_list = []
        for m in range(1, 13):
            sol_m = Solar.fromYmd(y, m, 15)
            lun_m = sol_m.getLunar()
            cc_m = dp.tr_ganzhi(lun_m.getMonthInGanZhiExact())
            can_m, chi_m = cc_m.split()
            lunar_m_num = ((m - 2) % 12) + 1
            sol_ln = Lunar.fromYmd(y, lunar_m_num, 15).getSolar()
            hm = chart.horoscope(f"{sol_ln.getYear()}-{sol_ln.getMonth():02d}-{sol_ln.getDay():02d}")
            ln_chi = dp.tr_iztro_key(hm.monthly.earthly_branch)
            ln_palace = palaces_by_chi[ln_chi]
            m_mut = [dp.tr_iztro_key(s) for s in (hm.monthly.mutagen or [])]
            tcn = reduce_1_to_9(ncn + m)
            m_score, m_elem_lbl = eval_element_harmony(can_m, chi_m, dhk)
            m_rels = check_chi_relations(chi_m, pillars, year_chi=chi_y)
            hits_ky_palace = (chi_m == ky_entry["chi"]) or (LUC_XUNG.get(chi_m) == ky_entry["chi"])
            if hits_ky_palace:
                m_score -= 2
            if chi_m == loc_entry["chi"]:
                m_score += 2
            if m_score >= 3:
                m_grade = "Thuận Khí"
            elif m_score >= 0:
                m_grade = "Ổn Định"
            else:
                m_grade = "Phòng Thủ"

            months_list.append({
                "month": m,
                "tiet_khi": MONTH_TIET_KHI[m],
                "can_chi": cc_m,
                "can": can_m,
                "chi": chi_m,
                "thang_ca_nhan": tcn,
                "luu_nguyet_thang_am": lunar_m_num,
                "luu_nguyet_cung": ln_palace["name"],
                "luu_nguyet_chi": ln_chi,
                "luu_nguyet_chinh_tinh": ln_palace["chinh_tinh"] or ["Vô Chính Diệu"],
                "luu_nguyet_loc": m_mut[0] if len(m_mut) > 0 else "",
                "luu_nguyet_ky": m_mut[3] if len(m_mut) > 3 else "",
                "elem_score": m_score,
                "elem_label": m_elem_lbl,
                "relations": m_rels,
                "hits_year_ky": hits_ky_palace,
                "grade": m_grade,
            })

        years_list.append({
            "year": y,
            "tuoi_mu": tuoi_mu,
            "is_past": y < current_year,
            "is_current": y == current_year,
            "can_chi": cc_y,
            "can": can_y,
            "chi": chi_y,
            "nap_am": nap_am_y,
            "dai_van_tu_vi": {
                "cung": dv_cung_label if is_dong_han else dv_palace["name"],
                "chi": dv_chi,
                "can_chi": f"{dv_palace['can']} {dv_chi}",
                "tuoi_range": dv_tuoi_range,
                "is_dong_han": is_dong_han,
                "chinh_tinh": dv_palace["chinh_tinh"] or ["Vô Chính Diệu"],
                "tu_hoa": dv_mut,
            },
            "luu_thai_tue": {
                "cung": ltt_palace["name"],
                "chi": ltt_chi,
                "can_chi": f"{ltt_palace['can']} {ltt_chi}",
                "is_than": ltt_palace["is_than"],
                "is_lai_nhan": ltt_palace["is_lai_nhan"],
                "chinh_tinh": ltt_palace["chinh_tinh"] or ["Vô Chính Diệu"],
                "phu_tinh": ltt_palace["phu_tinh"],
                "tap_tinh": ltt_palace["tap_tinh"],
                "xung_chieu": ltt_palace["xung_chieu"],
                "tam_hop": ltt_palace["tam_hop"],
                "giap_cung": ltt_palace["giap_cung"],
                "png_file": PALACE_TO_PNG.get(ltt_palace["name"], "00_Tinh_Ban_Bac_Phai_iztro.png"),
            },
            "tieu_han": {
                "cung": th_palace["name"],
                "chi": th_chi,
            },
            "luu_tu_hoa": luu_tu_hoa,
            "bazi_dai_van": bazi_dv,
            "bazi_relations": bazi_rels,
            "elem_score": elem_score,
            "elem_label": elem_label,
            "nam_ca_nhan": ncn,
            "pinnacle": pin_info,
            "kim_lau": kl,
            "hoang_oc": ho,
            "tam_tai": tt,
            "han_dan_gian_ap_dung": tuoi_mu >= 18,
            "total_score": total_score,
            "year_grade": year_grade,
            "age_stage": age_stage_profile(tuoi_mu),
            "months": months_list,
        })

    return {
        "ho_ten": prof["ho_ten"],
        "birth_year": birth_y,
        "end_year": birth_y + span_years - 1,
        "current_year": current_year,
        "span_years": span_years,
        "dung_hy_ky": dhk,
        "years": years_list,
    }


# ==============================================================================
# 2. BỘ SINH NỘI DUNG MARKDOWN CHUYÊN SÂU CHO TỪNG NĂM, THẬP KỶ & MỤC LỤC 90 NĂM
# ==============================================================================

def _build_month_narrative(yr: dict, m: dict, dhk: dict) -> tuple[str, str]:
    """Trả về (Sự kiện & Luận giải tháng, Tư vấn hành động cụ thể tháng)."""
    stage = yr["age_stage"]["code"]
    is_child = stage in ("AU_THO", "HOC_DUONG")
    pal = m["luu_nguyet_cung"]
    dom_adult, dom_child = PALACE_DOMAIN.get(pal, ("mọi mặt đời sống", "sinh hoạt và học tập"))
    dom = dom_child if is_child else dom_adult
    tcn = m["thang_ca_nhan"]
    tcn_title, tcn_hint = PERSONAL_MONTH_HINTS[tcn]
    stars_str = ", ".join(m["luu_nguyet_chinh_tinh"])
    organ = ZHI_ORGAN_MAP.get(m["chi"], "tổng thể cơ thể")

    rel_str = "; ".join(m["relations"][:2]) if m["relations"] else "khí tiết bình hòa không xung khắc gắt"
    ky_warn = ""
    if m["hits_year_ky"]:
        ky_info = yr["luu_tu_hoa"][3]
        ky_warn = f" Trục tháng chạm/xung cung Lưu Hóa Kỵ năm (**{ky_info['sao']}** tại **{ky_info['cung']}**), cần tăng gấp đôi cẩn trọng."

    # Luận giải sự kiện nổi bật của tháng
    analysis = (
        f"Lưu Nguyệt nhập **{pal} ({m['luu_nguyet_chi']})** tọa *{stars_str}*, kích hoạt mảng **{dom}**. "
        f"Khí tiết **{m['can_chi']}** ({m['elem_label']}; {rel_str}) kết hợp **Tháng Cá Nhân {tcn}** (*{tcn_title}*).{ky_warn}"
    )

    # Tư vấn hành động cụ thể theo độ tuổi & trạng thái tháng
    if stage == "AU_THO":
        if m["grade"] == "Phòng Thủ":
            action = f"Giữ ấm và theo dõi sát **{organ}**; giám sát chặt an toàn vui chơi/sông nước và tránh thay đổi môi trường đột ngột; ưu tiên nếp ăn ngủ đều đặn."
        else:
            action = f"Tăng cường vận động ngoài trời buổi sáng, kích thích giác quan qua trò chơi tương tác; bồi dưỡng nếp sinh hoạt vui vẻ ({tcn_hint}) và chăm sóc **{organ}**."
    elif stage == "HOC_DUONG":
        if m["grade"] == "Phòng Thủ":
            action = f"Giảm áp lực điểm số, ưu tiên ôn kỹ kiến thức nền và kiểm tra kỹ bài vở; bảo vệ giấc ngủ, thị lực cùng **{organ}**; tránh để trẻ thức khuya hoặc chơi trò mạo hiểm."
        else:
            action = f"Tận dụng đà thuận khí để đẩy mạnh đọc sách, rèn kỹ năng mới ({tcn_hint}), tham gia ngoại khóa bổ ích và khen ngợi kịp thời nỗ lực tự lập của con."
    elif stage == "TRUONG_THANH_KHOI_NGHIEP":
        if m["grade"] == "Phòng Thủ":
            action = f"Đi chậm chắc, không vay nợ hay ký cam kết vội vàng; tập trung hoàn thiện kỹ năng chuyên môn, lắng nghe cố vấn đi trước và giữ sức khỏe **{organ}**."
        else:
            action = f"Chủ động nắm cơ hội học tập/công việc ở mảng {dom}; {tcn_hint}, mở rộng mạng lưới lành mạnh và tích lũy khoản dự phòng đầu tiên."
    elif stage in ("SU_NGHIEP_GIA_DAO", "DINH_CAO_DI_SAN"):
        if m["grade"] == "Phòng Thủ":
            action = f"Áp dụng quy tắc **chậm 24 giờ** trước mọi giao dịch/hợp đồng lớn; rà soát giấy tờ pháp lý, giữ hòa khí gia đạo, bảo toàn tiền mặt và chủ động chăm sóc **{organ}**."
        elif m["grade"] == "Thuận Khí":
            action = f"Đẩy mạnh hiệu suất và thu hoạch ở mảng {dom}; {tcn_hint}; chốt mốc doanh thu/kế hoạch quan trọng và trích ngay tỷ lệ cố định vào quỹ dự phòng."
        else:
            action = f"Giữ nhịp ổn định ở mảng {dom}; {tcn_hint}; củng cố quy trình vận hành và duy trì lịch vận động bảo vệ **{organ}**."
    else:  # HAU_VAN_DUONG_SINH
        if m["grade"] == "Phòng Thủ":
            action = f"Ưu tiên nghỉ ngơi tĩnh dưỡng, theo dõi huyết áp – giấc ngủ và **{organ}**; tránh đi xa một mình lúc thời tiết cực đoan và không đứng ra bảo lãnh tài chính."
        else:
            action = f"Duy trì vận động nhẹ nhàng (đi bộ, dưỡng sinh), sum vầy cùng con cháu, chia sẻ kinh nghiệm sống ({tcn_hint}) và giữ tinh thần thư thái."

    return analysis, action


def _build_event_advisory_rows(yr: dict, dhk: dict) -> list[tuple[str, str, str]]:
    """Tạo bảng tư vấn sự kiện trọng điểm cho năm (hoặc bảng đối chiếu quá khứ)."""
    stage = yr["age_stage"]["code"]
    ltt = yr["luu_thai_tue"]
    loc = yr["luu_tu_hoa"][0]
    quyen = yr["luu_tu_hoa"][1]
    khoa = yr["luu_tu_hoa"][2]
    ky = yr["luu_tu_hoa"][3]
    organ_ltt = ZHI_ORGAN_MAP.get(ltt["chi"], "tổng thể cơ thể")
    is_clean_build = ("Không phạm" in yr["kim_lau"]) and ("(Tốt)" in yr["hoang_oc"]) and ("Không phạm" in yr["tam_tai"])

    if stage == "AU_THO":
        return [
            ("Sức khỏe & Đề kháng", f"Lưu Thái Tuế tại **{ltt['cung']} ({ltt['chi']})** (ứng *{organ_ltt}*); Lưu Kỵ **{ky['sao']}** tại **{ky['cung']}**.", "Theo dõi sát nhịp ăn ngủ, hô hấp/tiêu hóa vào các tháng Phòng Thủ; tiêm chủng và khám nhi định kỳ đúng lịch."),
            ("An toàn sinh hoạt & Đi lại", f"Tương tác Bát Tự: {'; '.join(yr['bazi_relations']) if yr['bazi_relations'] else 'bình hòa'}.", "Tuyệt đối giám sát trẻ 100% khi gần ao hồ, bể bơi, khu vực điện/nước nóng và khi di chuyển đường xa."),
            ("Phát triển giác quan & Ngôn ngữ", f"Lưu Lộc **{loc['sao']}** tại **{loc['cung']}** · Năm Cá Nhân **{yr['nam_ca_nhan']}**.", "Khuyến khích đọc truyện tranh, chơi ngoài trời buổi sáng và xây dựng nếp tự lập nhỏ mỗi ngày."),
            ("Không khí gia đình", f"Hành năm **{yr['can_chi']}** ({yr['elem_label']}).", f"Giữ không gian sống cân bằng Dụng–Hỷ Thần (**{' – '.join(dhk['dung_than'] + dhk['hy_than'])}**), tránh tranh cãi trước mặt trẻ."),
        ]
    if stage == "HOC_DUONG":
        return [
            ("Học tập & Thi cử", f"Lưu Khoa **{khoa['sao']}** tại **{khoa['cung']}** · Lưu Quyền **{quyen['sao']}** tại **{quyen['cung']}**.", "Lập thời khóa biểu học tập rõ ràng theo tháng Thuận Khí; dùng phương pháp sơ đồ tư duy/thực hành trực quan, tránh học nhồi khuya."),
            ("Tâm lý & Bạn bè", f"Lưu Thái Tuế tại **{ltt['cung']} ({ltt['chi']})** · Năm Cá Nhân **{yr['nam_ca_nhan']}**.", "Ba Mẹ trò chuyện như người bạn đồng hành mỗi tuần, lắng nghe trước khi góp ý, giúp con chọn nhóm bạn tích cực."),
            ("Định hướng Năng khiếu & Kỹ năng", f"Đỉnh Cao Kim Tự Tháp Chặng {yr['pinnacle']['stage']} (**Số {yr['pinnacle']['pinnacle']}**) · Đại vận Bát Tự **{yr['bazi_dai_van']['can_chi']}**.", "Cho con trải nghiệm thể thao, ngoại ngữ, công nghệ hoặc nghệ thuật phù hợp khí chất thay vì ép chạy theo trào lưu."),
            ("Sức khỏe & An toàn học đường", f"Lưu Kỵ **{ky['sao']}** tại **{ky['cung']}** · Ứng tạng *{organ_ltt}*.", "Bảo vệ thị lực, cột sống học đường, giấc ngủ đủ 8–9 giờ và giữ kỷ luật an toàn khi tham gia ngoại khóa/giao thông."),
        ]
    if stage == "HAU_VAN_DUONG_SINH":
        return [
            ("Sức khỏe & Tầm soát Y khoa", f"Lưu Thái Tuế tại **{ltt['cung']} ({ltt['chi']})** (ứng *{organ_ltt}*) · Lưu Kỵ **{ky['sao']}** tại **{ky['cung']}**.", "Khám tổng quát định kỳ 6 tháng/lần (tim mạch, huyết áp, chuyển hóa, xương khớp); giữ chế độ ăn ấm, ngủ sớm và vận động nhẹ."),
            ("Bảo toàn Tài sản & Kế thừa", f"Lưu Lộc **{loc['sao']}** tại **{loc['cung']}** · Lưu Tài chính năm **{yr['can_chi']}**.", "Ưu tiên kênh giữ tài sản an toàn, minh bạch giấy tờ thừa kế/pháp lý; tuyệt đối không tham gia đầu tư rủi ro cao hay bảo lãnh nợ."),
            ("Gia đạo & Con cháu", f"Năm Cá Nhân **{yr['nam_ca_nhan']}** ({PERSONAL_YEAR_THEMES[yr['nam_ca_nhan']][0]}).", "Giữ vai trò điểm tựa tinh thần ấm áp cho con cháu, truyền trao kinh nghiệm sống nhưng tôn trọng quyền tự quyết của thế hệ sau."),
            ("Đời sống tinh thần & Dưỡng sinh", f"Đỉnh Cao Chặng {yr['pinnacle']['stage']} (**Số {yr['pinnacle']['pinnacle']}**) · Thách thức **{yr['pinnacle']['challenge']}**.", "Thực hành thiền thở, đọc sách, trồng cây/đi dạo buổi sáng và làm thiện nguyện vừa sức để nuôi dưỡng phúc ấm gia tộc."),
        ]

    # Người trưởng thành (18–65 tuổi mụ)
    an_cu_advice = (
        "Năm **đại cát sạch hạn** (không Kim Lâu, không Tam Tai, Hoang Ốc tốt) — rất thuận lợi để đứng tên mua nhà đất, an cư, xây sửa lớn hoặc mở rộng pháp nhân."
        if is_clean_build else
        f"Có yếu tố cần lưu ý ({yr['kim_lau']} · {yr['hoang_oc']} · {yr['tam_tai']}) — ưu tiên sửa sang nhẹ, tích lũy vốn/chọn quỹ đất; nếu buộc động thổ xây dựng lớn nên cân nhắc thủ tục mượn tuổi và kiểm tra pháp lý kỹ."
    )
    return [
        ("Sự nghiệp & Dự án cốt lõi", f"Đại vận Tử Vi **{yr['dai_van_tu_vi']['cung']}** + Lưu Lộc **{loc['sao']}** (**{loc['cung']}**) & Lưu Quyền **{quyen['sao']}** (**{quyen['cung']}**).", f"Tập trung nguồn lực vào các tháng Thuận Khí để đẩy mũi nhọn ở mảng {PALACE_DOMAIN[loc['cung']][0]}; tận dụng Lưu Khoa **{khoa['sao']}** để nâng chuẩn chuyên môn và uy tín."),
        ("Tài chính, Đầu tư & Rủi ro pháp lý", f"Lưu Kỵ **{ky['sao']}** tại **{ky['cung']}** · Khí năm **{yr['can_chi']}** ({yr['elem_label']}).", f"Khóa chặt lỗ rò tại mảng {PALACE_DOMAIN[ky['cung']][0]}; kiểm tra kỹ hợp đồng, thuế vụ và dòng tiền dự phòng tối thiểu 6 tháng chi phí; không đầu cơ vượt ngưỡng vào tháng Phòng Thủ."),
        ("Gia đạo, Hôn nhân & Đối tác", f"Lưu Thái Tuế tại **{ltt['cung']} ({ltt['chi']})** · Tương tác Tứ Trụ: {'; '.join(yr['bazi_relations']) if yr['bazi_relations'] else 'bình hòa'}.", "Duy trì giao tiếp minh bạch, lắng nghe bạn đời/người thân; áp dụng nguyên tắc hạ nhiệt trước khi tranh luận khi gặp tháng xung khắc."),
        ("Sức khỏe & An toàn thân thể", f"Địa chi **{ltt['chi']}** ứng **{organ_ltt}** · Năm Cá Nhân **{yr['nam_ca_nhan']}**.", f"Chủ động tầm soát sức khỏe định kỳ, giữ nếp sinh hoạt bổ trợ **{' – '.join(dhk['dung_than'] + dhk['hy_than'])}**, đặc biệt chăm sóc **{organ_ltt}** vào các tháng Phòng Thủ."),
        ("An cư, Mua đất & Khởi sự lớn", f"{yr['kim_lau']} · {yr['hoang_oc']} · {yr['tam_tai']}.", an_cu_advice),
    ]


def render_year_markdown(facts: dict, data90: dict, yr: dict) -> str:
    ho_ten = data90["ho_ten"]
    dhk = data90["dung_hy_ky"]
    y = yr["year"]
    tuoi = yr["tuoi_mu"]
    stage = yr["age_stage"]
    ltt = yr["luu_thai_tue"]
    dv_tv = yr["dai_van_tu_vi"]
    dv_bt = yr["bazi_dai_van"]
    th = yr["tieu_han"]
    py_title, py_desc = PERSONAL_YEAR_THEMES[yr["nam_ca_nhan"]]

    # Đường dẫn ảnh mũi tên đỏ từ Luu_Nien_90_Nam/0X_Thap_Ky_.../ -> ../../assets/...
    img_rel = f"../../assets/{ltt['png_file']}"
    img_overview = "../../assets/00_Tinh_Ban_Bac_Phai_iztro.png"

    thuan_months = [f"Tháng {m['month']}" for m in yr["months"] if m["grade"] == "Thuận Khí"]
    phong_months = [f"Tháng {m['month']}" for m in yr["months"] if m["grade"] == "Phòng Thủ"]
    on_months = [f"Tháng {m['month']}" for m in yr["months"] if m["grade"] == "Ổn Định"]

    time_badge = "QUÁ KHỨ — DÙNG ĐỐI CHIẾU KIỂM NGHIỆM" if yr["is_past"] else ("NĂM HIỆN TẠI — HÀNH ĐỘNG TRỌNG TÂM" if yr["is_current"] else "TƯƠNG LAI — HOẠCH ĐỊNH CHIẾN LƯỢC")

    lines = [
        f"# LƯU NIÊN NĂM {y} ({yr['can_chi'].upper()}) — {ho_ten.upper()} ({tuoi} TUỔI MỤ)",
        "",
        f"> **Phân loại mốc thời gian:** `{time_badge}` · **Giai đoạn cuộc đời:** {stage['label']}  ",
        f"> **Dữ kiện gốc khóa cứng:** {ho_ten} ({facts['tuvi']['am_duong']} · {facts['profile'].get('noi_sinh', 'Việt Nam')} · Tứ Trụ `{facts['bazi']['tu_tru_full']}` · {facts['tuvi']['cuc']} · Dụng/Hỷ Thần: **{' – '.join(dhk['dung_than'] + dhk['hy_than'])}**).  ",
        f"> **Đánh giá tổng quan năm {y}:** **{yr['year_grade']}** *(Điểm hòa khí tổng hợp: `{yr['total_score']:+d}`)*.",
        "",
        "---",
        "",
        f"## I. BẢNG THÔNG SỐ TẤT ĐỊNH & ẢNH MINH CHỨNG TINH BÀN NĂM {y}",
        "",
        "| Trục Hệ Thống | Tọa Độ Chính Xác Năm " + str(y) + " | Ý Nghĩa Cốt Lõi |",
        "| :--- | :--- | :--- |",
        f"| **Can Chi & Nạp Âm Năm** | **{yr['can_chi']}** · Nạp Âm: *{yr['nap_am']}* | {yr['elem_label']} |",
        f"| **Tuổi Mụ & Giai Đoạn** | **{tuoi} tuổi mụ** ({stage['label']}) | Trọng tâm: {stage['focus']} |",
        f"| **Đại Vận Tử Vi (10 năm)** | " + (f"**{dv_tv['cung']}** *({dv_tv['tuoi_range']})*" if dv_tv.get("is_dong_han") else f"Cung **{dv_tv['cung']} ({dv_tv['can_chi']})** *(nhịp {dv_tv['tuoi_range']}t)*") + f" | Chính tinh: *{', '.join(dv_tv['chinh_tinh'])}* |",
        f"| **Lưu Thái Tuế Năm {y}** | Cung **{ltt['cung']} ({ltt['can_chi']})**" + (" *(trùng Cung Thân)*" if ltt["is_than"] else "") + (" *(trùng Lai Nhân Cung)*" if ltt["is_lai_nhan"] else "") + f" | Tọa thủ: *{', '.join(ltt['chinh_tinh'])}* |",
        f"| **Tiểu Hạn Năm {y}** | Cung **{th['cung']} ({th['chi']})** | Cộng hưởng trực tiếp biến động cá nhân trong năm |",
        f"| **Đại Vận Bát Tự** | **{dv_bt['can_chi']}** *(giai đoạn {dv_bt['nam']})* | Khung khí hậu 10 năm chi phối nền tảng năm {y} |",
        f"| **Tương Tác Tứ Trụ Gốc** | {'; '.join(yr['bazi_relations']) if yr['bazi_relations'] else 'Bình hòa với cả 4 trụ gốc'} | Mức độ kích hoạt biến động (Xung/Hợp/Trùng) |",
        f"| **Thần Số Học Năm {y}** | **Năm Cá Nhân {yr['nam_ca_nhan']}** (*{py_title}*) · Đỉnh Cao Chặng {yr['pinnacle']['stage']} (**Số {yr['pinnacle']['pinnacle']}**) · Thách thức **{yr['pinnacle']['challenge']}** | Chủ đề năm: {py_desc} |",
        f"| **Hạn Dân Gian** | " + (f"Chưa áp dụng Kim Lâu / Hoang Ốc cho tuổi nhỏ (`≤ 17` tuổi) · Chỉ tham khảo Tam Tai: **{yr['tam_tai']}**" if tuoi <= 17 else f"**{yr['kim_lau']}** · **{yr['hoang_oc']}** · **{yr['tam_tai']}**") + " | " + ("Tuổi nhỏ chưa xét hạn xây dựng/cưới hỏi; chỉ giữ an toàn vận động nếu gặp Tam Tai" if tuoi <= 17 else "Cơ sở cân nhắc việc trọng đại (an cư, khởi công)") + " |",
        "",
        f"### Ảnh Minh Chứng Tinh Bàn — Mũi Tên Chỉ Cung Lưu Thái Tuế Năm {y} (`{ltt['cung']} — {ltt['chi']}`)",
        "",
        f"![Cung Lưu Thái Tuế năm {y}: {ltt['cung']} ({ltt['chi']}) — {ho_ten}]({img_rel})",
        "",
        "### Tách Bạch 3 Tầng Sao Tại Cung Lưu Thái Tuế & 4 Tọa Độ Lưu Tứ Hóa",
        f"- **Sao Tọa Thủ tại {ltt['cung']} ({ltt['can_chi']}):** Chính tinh: *{', '.join(ltt['chinh_tinh'])}* | Phụ tinh: *{', '.join(ltt['phu_tinh']) if ltt['phu_tinh'] else 'Không'}* | Tạp tinh: *{', '.join(ltt['tap_tinh'][:8]) if ltt['tap_tinh'] else 'Không'}*.",
        f"- **Xung Chiếu (Đối Cung):** {ltt['xung_chieu']}.",
        f"- **Tam Hợp Hội Chiếu:** {' · '.join(ltt['tam_hop'])}.",
        f"- **Giáp Cung:** {' · '.join(ltt['giap_cung'])}.",
        "- **Tứ Hóa Lưu Niên Can " + yr["can"] + ":**",
    ]

    for item in yr["luu_tu_hoa"]:
        role_hint = {
            "Lưu Hóa Lộc": "mở dòng lộc, cơ hội thuận lợi và nguồn lực mới",
            "Lưu Hóa Quyền": "tăng quyền chủ động, năng lực thực thi và bước tiến vị thế",
            "Lưu Hóa Khoa": "mang quý nhân, danh tiếng, học vấn và khả năng hóa giải êm đẹp",
            "Lưu Hóa Kỵ": "điểm áp lực/chướng ngại trọng tâm cần siết kỷ luật phòng ngừa",
        }[item["loai"]]
        lines.append(f"  - **{item['loai']} → {item['sao']}** nhập cung **{item['cung']} ({item['chi']})**: {role_hint}.")

    lines += [
        "",
        "---",
        "",
        f"## II. CHI TIẾT 12 THÁNG NĂM {y} ({yr['can_chi']}) — LỊCH PHÁP, SỰ KIỆN & TƯ VẤN HÀNH ĐỘNG",
        "",
        "| Tháng (DL) | Tiết Khí · Can Chi · Tháng CN | Lưu Nguyệt · Khí Hành | Diễn Biến & Sự Kiện Trọng Tâm | Tư Vấn Phải Làm Gì Trong Tháng |",
        "| :---: | :--- | :--- | :--- | :--- |",
    ]

    for m in yr["months"]:
        analysis, action = _build_month_narrative(yr, m, dhk)
        am_tag = f"T{m.get('luu_nguyet_thang_am', m['month']):02d} ÂL"
        lines.append(
            f"| **Tháng {m['month']:02d}/{y}** | {m['tiet_khi']}<br>**{m['can_chi']}** · TCN **{m['thang_ca_nhan']}** | **{m['luu_nguyet_cung']} ({m['luu_nguyet_chi']})** *({am_tag})*<br>*{m['grade']}* | {analysis} | {action} |"
        )

    lines += [
        "",
        f"**Tóm lược nhịp Động – Tĩnh 12 tháng năm {y}:**",
        f"- **Nhóm tháng Thuận Khí (đẩy mạnh mục tiêu):** {', '.join(thuan_months) if thuan_months else 'Phân bổ đều theo nhịp ổn định'}.",
        f"- **Nhóm tháng Ổn Định (duy trì & củng cố):** {', '.join(on_months) if on_months else 'Không có'}.",
        f"- **Nhóm tháng Phòng Thủ (siết kỷ luật & bảo vệ sức khỏe):** {', '.join(phong_months) if phong_months else 'Không có tháng cảnh báo gắt'}.",
        "",
        "---",
        "",
    ]

    # Phần III: Hộp Đối Chiếu Quá Khứ HOẶC Bảng Tư Vấn Sự Kiện Trọng Điểm
    events = _build_event_advisory_rows(yr, dhk)
    if yr["is_past"]:
        lines += [
            f"## III. HỘP ĐỐI CHIẾU QUÁ KHỨ & TƯ VẤN RÚT KINH NGHIỆM (NĂM {y})",
            "",
            f"> *Vì năm **{y} ({yr['can_chi']} — {tuoi} tuổi mụ)** đã đi qua, bảng dưới đây giúp {stage['audience'].lower()} đối chiếu lại các dấu mốc thực tế từng xảy ra (trên 3 trục Tử Vi – Bát Tự – Thần Số Học) để kiểm chứng độ khớp lá số và rút bài học cho chu kỳ tương tự trong tương lai.*",
            "",
            "| Hạng Mục Đối Chiếu | Tín Hiệu Khóa Cứng Trên Lá Số | Dấu Ấn Thực Tế Dễ Xảy Ra & Bài Học Ứng Dụng |",
            "| :--- | :--- | :--- |",
        ]
        for cat, sig, adv in events:
            lines.append(f"| **{cat}** | {sig} | {adv} |")
    else:
        lines += [
            f"## III. TƯ VẤN PHẢI LÀM GÌ CHO TỪNG SỰ KIỆN TRỌNG ĐIỂM NĂM {y}",
            "",
            "| Mảng Sự Kiện Trọng Điểm | Căn Cứ Trên Tinh Bàn & Bát Tự Năm " + str(y) + " | Hành Động Cụ Thể Cần Thực Hiện |",
            "| :--- | :--- | :--- |",
        ]
        for cat, sig, adv in events:
            lines.append(f"| **{cat}** | {sig} | {adv} |")

    loc_cung = yr["luu_tu_hoa"][0]["cung"]
    ky_cung = yr["luu_tu_hoa"][3]["cung"]
    lines += [
        "",
        "---",
        "",
        "## IV. DẪN CHỨNG HỌC THUẬT · KẾT LUẬN · TƯ VẤN TỔNG KẾT NĂM " + str(y),
        "",
        f"> **Dẫn chứng (Dữ kiện & Sách/Chương/Mục):** Dữ liệu lưu niên năm **{y} ({yr['can_chi']} — {tuoi} tuổi mụ)** tính tất định qua `iztro-py` Bắc phái (Đại Vận **{dv_tv['cung']}**, Lưu Thái Tuế **{ltt['cung']} {ltt['chi']}**, Tiểu Hạn **{th['cung']}**, Lưu Tứ Hóa Can **{yr['can']}**: *Lộc {yr['luu_tu_hoa'][0]['sao']}, Quyền {yr['luu_tu_hoa'][1]['sao']}, Khoa {yr['luu_tu_hoa'][2]['sao']}, Kỵ {yr['luu_tu_hoa'][3]['sao']}*), `lunar_python` 24 Tiết Khí (Đại Vận Bát Tự **{dv_bt['can_chi']}**, 12 Can Chi tháng Tiết Khí) và Thần Số Học (**Năm Cá Nhân {yr['nam_ca_nhan']}**, Đỉnh Cao Chặng {yr['pinnacle']['stage']} Số **{yr['pinnacle']['pinnacle']}**). Cơ sở cổ thư: *Tử Vi Đẩu Số Toàn Thư* (**Quyển 3 — Đại Hạn, Tiểu Hạn & Lưu Niên Tứ Hóa Luận**), *Tử Vi Đẩu Số Tân Biên* (**Chương V — Cách Xem Đại/Tiểu/Nguyệt Hạn**), *Tử Bình Chân Thuyên* (**Thiên Luận Hành Vận**), *Cùng Thông Bảo Giám* (**Điều Hậu 12 Nguyệt Lệnh**), *Trích Thiên Tủy Xiển Vi* (**Chương Tuế Vận**), *Numerology: The Complete Guide Vol. 2* (**Part V — Personal Years & Months**, Goodwin) và *The Complete Book of Numerology* (**Ch. 9–10**, Phillips).",
        f"> **Kết luận cho {stage['audience'].lower()}:** Năm **{y} ({yr['can_chi']})** xếp mức **{yr['year_grade']}**. Cơ hội sáng nhất nằm tại trục **{loc_cung}** (*Lưu Hóa Lộc → {yr['luu_tu_hoa'][0]['sao']}*), trong khi điểm cần siết chặt kỷ luật nhất nằm ở cung **{ky_cung}** (*Lưu Hóa Kỵ → {yr['luu_tu_hoa'][3]['sao']}*) và tạng phủ ứng cung Lưu Thái Tuế (**{ZHI_ORGAN_MAP.get(ltt['chi'], 'tổng thể')}**).",
        f"> **Tư vấn phải làm gì:** (1) Ưu tiên triển khai các việc quan trọng vào nhóm tháng Thuận Khí ({', '.join(thuan_months) if thuan_months else 'các tháng đầu – giữa năm'}) để tận dụng dòng khí **{' – '.join(dhk['dung_than'] + dhk['hy_than'])}**; (2) Chủ động phòng ngừa rủi ro và giảm tốc vào nhóm tháng Phòng Thủ ({', '.join(phong_months) if phong_months else 'khi giao mùa cuối năm'}), đặc biệt giữ kỷ luật ở mảng **{PALACE_DOMAIN[ky_cung][1 if stage['code'] in ('AU_THO', 'HOC_DUONG') else 0]}**; (3) Duy trì đều đặn nếp sinh hoạt điều hậu và chăm sóc **{ZHI_ORGAN_MAP.get(ltt['chi'], 'sức khỏe tổng quát')}** xuyên suốt 12 tháng.",
        "",
        "### Bảng Tham Chiếu Nguồn Tài Liệu Sử Dụng Cho Năm " + str(y),
        "",
        "| Hạng Mục | Bộ Sách / Tài Liệu Tham Chiếu | Quyển · Chương · Mục Cụ Thể |",
        "| :--- | :--- | :--- |",
        "| Lưu Thái Tuế, Đại/Tiểu/Nguyệt Hạn & Lưu Tứ Hóa | *Tử Vi Đẩu Số Toàn Thư* (Trần Đoàn – La Hồng Tiên) & *Tử Vi Đẩu Số Tân Biên* (Vân Đằng Thái Thứ Lang) | Quyển 1 (*Thập Can Tứ Hóa Biểu*), Quyển 3 (*Đại/Tiểu/Lưu Niên Luận*); Chương V (*Cách Xem Vận Hạn*) |",
        "| Dụng Thần, Điều Hậu & Hành Vận Bát Tự | *Cùng Thông Bảo Giám* (Dư Xuân Đài), *Tử Bình Chân Thuyên* (Thẩm Hiếu Chiêm), *Trích Thiên Tủy Xiển Vi* (Lưu Bá Ôn – Nhậm Thiết Tiều) | Mục *Điều Hậu 12 Nguyệt Lệnh*; *Thiên Luận Dụng Thần & Hành Vận*; *Chương Tuế Vận* |",
        "| Năm Cá Nhân, 12 Tháng Cá Nhân & Kim Tự Tháp | *Numerology: The Complete Guide Vol. 2* (Matthew Oliver Goodwin) & *The Complete Book of Numerology* (David A. Phillips) | Vol. 2 *Part V (Cycles, Pinnacles, Personal Years & Months)*; *Chapter 9–10* |",
        "| Liên Kết 12 Cung ↔ Tạng Phủ & Tam Tài | *Hoàng Đế Nội Kinh — Tố Vấn* & *Thiên Kỷ — Thiên Cơ Đạo / Nhân Kỷ* (Thầy Nghê Hải Hạ) | *Tý Ngọ Lưu Chú*; *Khẩu Quyết 12 Địa Chi Tạng Phủ & Nguyên Lý Tam Tài* |",
        "",
        "*Ghi chú học thuật: Hồ sơ lưu niên mang giá trị tham khảo nhận thức bản thân, đối chiếu chu kỳ lịch sử và hoạch định phòng ngừa chủ động; không thay thế tư vấn y khoa hay pháp lý chuyên ngành.*",
    ]
    return "\n".join(lines) + "\n"


def render_decade_overview_md(facts: dict, data90: dict, dec_idx: int, dec_years: list[dict]) -> str:
    ho_ten = data90["ho_ten"]
    dhk = data90["dung_hy_ky"]
    y1, y2 = dec_years[0]["year"], dec_years[-1]["year"]
    t1, t2 = dec_years[0]["tuoi_mu"], dec_years[-1]["tuoi_mu"]

    best_yrs = [f"**{x['year']} ({x['can_chi']})**" for x in dec_years if x["total_score"] >= 3]
    caution_yrs = [f"**{x['year']} ({x['can_chi']})**" for x in dec_years if x["total_score"] <= -3]
    clean_build_yrs = [
        f"**{x['year']} ({x['can_chi']})**"
        for x in dec_years
        if (x["tuoi_mu"] >= 18) and ("Không phạm" in x["kim_lau"]) and ("(Tốt)" in x["hoang_oc"]) and ("Không phạm" in x["tam_tai"])
    ]
    all_child_decade = all(x["tuoi_mu"] <= 17 for x in dec_years)

    lines = [
        f"# TỔNG QUAN THẬP KỶ {dec_idx:02d} ({y1} – {y2} · TUỔI MỤ {t1} – {t2}): {ho_ten.upper()}",
        "",
        f"> **Phạm vi chặng 10 năm:** Từ năm **{y1} ({dec_years[0]['can_chi']})** đến năm **{y2} ({dec_years[-1]['can_chi']})** · **Giai đoạn:** {dec_years[0]['age_stage']['label']} → {dec_years[-1]['age_stage']['label']}.  ",
        f"> **Hệ quy chiếu khóa cứng:** Bắc Phái (`iztro-py`) · Bát Tự 24 Tiết Khí (`lunar_python`) · Thần Số Học Song Hệ · Dụng/Hỷ Thần: **{' – '.join(dhk['dung_than'] + dhk['hy_than'])}**.",
        "",
        "---",
        "",
        f"## I. BẢNG TỔNG HỢP 10 NĂM ({y1} – {y2})",
        "",
        "| Năm | Can Chi | Tuổi Mụ | NCN | ĐV Bát Tự | Lưu Thái Tuế (Cung) | Lưu Lộc → Lưu Kỵ | Hạn (KL · HỐ · TT) | Đánh Giá Năm | Tệp Chi Tiết 12 Tháng |",
        "| :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- | :--- | :--- |",
    ]

    for x in dec_years:
        slug_cc = ascii_slug(x["can_chi"])
        fname = f"Nam_{x['year']}_{slug_cc}.md"
        loc = x["luu_tu_hoa"][0]
        ky = x["luu_tu_hoa"][3]
        tt_s = "0 TT" if "Không phạm" in x["tam_tai"] else "**Tam Tai**"
        if x["tuoi_mu"] <= 17:
            han_col = f"Chưa áp dụng (≤17t) · {tt_s}"
        else:
            kl_s = "Sạch KL" if "Không phạm" in x["kim_lau"] else x["kim_lau"].replace("Phạm ", "")
            ho_s = x["hoang_oc"].split("(")[0].strip()
            han_col = f"{kl_s} · {ho_s} · {tt_s}"
        lines.append(
            f"| **{x['year']}** | {x['can_chi']} | {x['tuoi_mu']} | **{x['nam_ca_nhan']}** | {x['bazi_dai_van']['can_chi']} | {x['luu_thai_tue']['cung']} ({x['luu_thai_tue']['chi']}) | Lộc: *{loc['sao']}* ({loc['cung']})<br>Kỵ: *{ky['sao']}* ({ky['cung']}) | {han_col} | {x['year_grade']} | `{fname}` |"
        )

    lines += [
        "",
        "---",
        "",
        f"## II. CHIẾN LƯỢC TỔNG THỂ THẬP KỶ {y1} – {y2}",
        "",
        f"- **Nhóm năm Vượng Khí nổi bật trong thập kỷ:** {', '.join(best_yrs) if best_yrs else 'Phân bổ cân bằng, ưu tiên các năm không phạm Tam Tai và hợp Dụng Thần'}.",
        f"- **Nhóm năm Cần Siết Kỷ Luật & Phòng Thủ:** {', '.join(caution_yrs) if caution_yrs else 'Không có năm xung khắc cực đoan; vẫn giữ phòng thủ vào các tháng Kỵ Thần'}.",
        f"- **Nhóm năm Sạch Hạn Dân Gian (thuận an cư / việc lớn):** " + ("Giai đoạn tuổi nhỏ (`≤ 17` tuổi) chưa áp dụng hạn Kim Lâu / Hoang Ốc xây dựng – cưới hỏi." if all_child_decade else (', '.join(clean_build_yrs) if clean_build_yrs else 'Không có năm sạch hoàn toàn cả 3 hạn; khi làm việc lớn cân nhắc chọn tháng đẹp hoặc mượn tuổi')) + ".",
        "",
        f"> **Dẫn chứng (Dữ kiện & Sách/Chương/Mục):** Tổng hợp tất định 10 năm liên tiếp `{y1}–{y2}` (120 tháng) từ động cơ `iztro-py`, `lunar_python` và Pythagoras/Phillips của {ho_ten}; đối chiếu *Tử Vi Đẩu Số Toàn Thư* (**Quyển 3 — Đại Hạn & Lưu Niên**), *Tử Bình Chân Thuyên* (**Thiên Luận Hành Vận**) và *Numerology: The Complete Guide Vol. 2* (**Part V**, Goodwin).",
        f"> **Kết luận cho người xem:** Thập kỷ **{y1}–{y2}** (tuổi mụ {t1}–{t2}) mang lại bức tranh rất rõ giữa các năm thuận khí để bứt phá/tích lũy và các năm cần phòng thủ giữ an toàn. Mở trực tiếp từng tệp `Nam_YYYY_*.pdf` để xem chi tiết 12 tháng, ảnh mũi tên cung Lưu Thái Tuế và bảng hành động từng sự kiện.",
        f"> **Tư vấn phải làm gì:** (1) Đánh dấu lịch các năm Vượng Khí ({', '.join(best_yrs[:3]) if best_yrs else f'{y1}–{y2}'}) làm trọng tâm triển khai mục tiêu lớn của thập kỷ; (2) Với các năm Phòng Thủ ({', '.join(caution_yrs[:3]) if caution_yrs else 'các năm phạm Tam Tai/Lưu Kỵ'}), ưu tiên giữ tiền mặt, kiểm tra sức khỏe định kỳ và không đầu cơ mạo hiểm; (3) Mở đúng tệp năm hiện tại vào đầu mỗi quý để đối chiếu lịch hành động 12 tháng.",
    ]
    return "\n".join(lines) + "\n"


def render_90y_master_index_md(facts: dict, data90: dict) -> str:
    ho_ten = data90["ho_ten"]
    dhk = data90["dung_hy_ky"]
    by, ey = data90["birth_year"], data90["end_year"]
    yrs = data90["years"]

    golden = [x for x in yrs if x["total_score"] >= 3 and x["year"] >= data90["current_year"]]
    past_key = [x for x in yrs if x["is_past"] and (x["total_score"] >= 3 or x["total_score"] <= -3)]

    lines = [
        f"# MỤC LỤC LƯU NIÊN TRỌN ĐỜI 90 NĂM ({by} – {ey}): {ho_ten.upper()}",
        "",
        f"> **Phạm vi trọn đời:** **90 năm liên tiếp** từ năm sinh **{by}** (1 tuổi mụ) đến năm **{ey}** (90 tuổi mụ) = **1.080 tháng chi tiết**, chia gọn thành **09 Thập Kỷ (10 năm/thư mục)**.  ",
        f"> **Định dạng xuất bản:** Mỗi năm có **01 tệp Markdown (`.md`)** và **01 tệp PDF (`.pdf`)** riêng biệt (có ảnh chụp mũi tên cung Lưu Thái Tuế, bảng 12 tháng, hộp Đối Chiếu Quá Khứ / Tư Vấn Sự Kiện Tương Lai và trích dẫn Sách/Chương/Mục chuẩn xác).  ",
        f"> **Cơ sở Dụng Thần khóa cứng:** Dụng Thần **{' – '.join(dhk['dung_than'])}** · Hỷ Thần **{' – '.join(dhk['hy_than'])}** · Kỵ Thần **{' – '.join(dhk['ky_than'])}** *({dhk['method']})*.",
        "",
        "---",
        "",
        "## I. DANH MỤC 09 THẬP KỶ TRỌN ĐỜI (CẤU TRÚC THƯ MỤC)",
        "",
        "| Thập Kỷ | Khoảng Năm | Tuổi Mụ | Giai Đoạn Cuộc Đời | Thư Mục & Tệp Tổng Quan (MD + PDF) | Số Tệp Năm |",
        "| :---: | :---: | :---: | :--- | :--- | :---: |",
    ]

    for dec_idx in range(1, 10):
        chunk = yrs[(dec_idx - 1) * 10: dec_idx * 10]
        if not chunk:
            continue
        dy1, dy2 = chunk[0]["year"], chunk[-1]["year"]
        dt1, dt2 = chunk[0]["tuoi_mu"], chunk[-1]["tuoi_mu"]
        folder = f"{dec_idx:02d}_Thap_Ky_{dy1}_{dy2}"
        lines.append(
            f"| **Thập kỷ {dec_idx:02d}** | `{dy1} – {dy2}` | {dt1} – {dt2}t | {chunk[0]['age_stage']['label']} | `{folder}/00_Tong_Quan_Thap_Ky_{dy1}_{dy2}.md` *(+ PDF)* | 10 năm (120 tháng) |"
        )

    lines += [
        "",
        "---",
        "",
        "## II. CÁC CỘT MỐC NỔI BẬT ĐỂ ĐỐI CHIẾU QUÁ KHỨ & ĐÓN ĐẦU TƯƠNG LAI",
        "",
        f"- **Mốc Quá Khứ tiêu biểu để kiểm nghiệm độ khớp lá số (trước {data90['current_year']}):** "
        + (", ".join(f"**{x['year']}** ({x['tuoi_mu']}t · {x['can_chi']} · {x['year_grade'].split('—')[0].strip()})" for x in past_key[:10]) if past_key else f"Đương số sinh năm {by}, trọng tâm giai đoạn hiện tại và tương lai."),
        f"- **Mốc Tương Lai Vượng Khí nổi bật (từ {data90['current_year']} trở đi):** "
        + (", ".join(f"**{x['year']}** ({x['tuoi_mu']}t · {x['can_chi']} · NCN {x['nam_ca_nhan']})" for x in golden[:12]) if golden else "Xem chi tiết bảng từng thập kỷ."),
        "",
        "---",
        "",
        f"## III. BẢNG TRA CỨU NHANH 90 NĂM TRỌN ĐỜI ({by} – {ey})",
        "",
        "| Năm | Can Chi | Tuổi | NCN | ĐV Bát Tự | Lưu Thái Tuế | Lưu Lộc · Lưu Kỵ | Đánh Giá |",
        "| :---: | :---: | :---: | :---: | :---: | :--- | :--- | :--- |",
    ]

    for x in yrs:
        loc = x["luu_tu_hoa"][0]
        ky = x["luu_tu_hoa"][3]
        lines.append(
            f"| **{x['year']}** | {x['can_chi']} | {x['tuoi_mu']} | {x['nam_ca_nhan']} | {x['bazi_dai_van']['can_chi']} | {x['luu_thai_tue']['cung']} ({x['luu_thai_tue']['chi']}) | Lộc: {loc['sao']} ({loc['cung']}) · Kỵ: {ky['sao']} ({ky['cung']}) | {x['year_grade'].split('—')[0].strip()} |"
        )

    lines += [
        "",
        f"> **Dẫn chứng (Dữ kiện & Sách/Chương/Mục):** Toàn bộ bảng 90 năm (`{by}–{ey}`, 1.080 tháng) được tính tất định qua `iztro-py` Bắc phái, `lunar_python` 24 Tiết Khí và Pythagoras/Phillips; đối chiếu *Tử Vi Đẩu Số Toàn Thư* (**Quyển 3**), *Tử Bình Chân Thuyên* (**Thiên Luận Hành Vận**) và *Goodwin Vol. 2* (**Part V**).",
        f"> **Kết luận cho người xem:** Bộ lưu niên 90 năm này vừa là **sổ kiểm chứng quá khứ** (đối chiếu các năm đã qua để thấy rõ quy luật vận hành của bản mệnh), vừa là **la bàn chiến lược dài hạn** cho mọi quyết định học tập, sự nghiệp, tài sản và dưỡng sinh suốt cuộc đời.",
        f"> **Tư vấn phải làm gì:** (1) Mở 2–3 năm biến động lớn trong quá khứ để đối chiếu thực tế và cảm nhận độ khớp của lá số; (2) Lưu riêng thư mục thập kỷ hiện tại lên điện thoại/máy tính để đầu mỗi năm và đầu mỗi tháng mở đúng tệp `Nam_YYYY_*.pdf` làm lịch hành động; (3) Với mỗi năm sắp tới có Lưu Kỵ rơi vào cung trọng yếu, chủ động chuẩn bị trước ít nhất 3–6 tháng.",
    ]
    return "\n".join(lines) + "\n"


def run_for_member(member_dir: Path, current_year: int = 2026, span_years: int = 90) -> dict:
    fact_files = list(member_dir.glob("facts_*.json"))
    if not fact_files:
        raise FileNotFoundError(f"Không tìm thấy facts_*.json trong {member_dir}")
    facts = json.loads(fact_files[0].read_text(encoding="utf-8"))
    slug = member_dir.name

    data90 = compute_90y_data(facts, current_year=current_year, span_years=span_years)

    # Lưu Ground Truth JSON 90 năm cho QA V3.0
    out_json = member_dir / f"lifetime_90y_{slug}.json"
    out_json.write_text(json.dumps(data90, ensure_ascii=False, indent=2), encoding="utf-8")

    # Sinh thư mục Luu_Nien_90_Nam/ với 9 thập kỷ + 90 file năm + 9 tổng quan thập kỷ + 1 mục lục
    ln_root = member_dir / "Luu_Nien_90_Nam"
    ln_root.mkdir(parents=True, exist_ok=True)

    # 1. Mục lục 90 năm
    idx_md = ln_root / "00_MUC_LUC_90_NAM_TRON_DOI.md"
    idx_md.write_text(render_90y_master_index_md(facts, data90), encoding="utf-8")

    # 2. 9 Thập kỷ × 10 năm
    year_md_count = 0
    dec_md_count = 0
    yrs = data90["years"]
    for dec_idx in range(1, (span_years + 9) // 10 + 1):
        chunk = yrs[(dec_idx - 1) * 10: dec_idx * 10]
        if not chunk:
            continue
        dy1, dy2 = chunk[0]["year"], chunk[-1]["year"]
        dec_dir = ln_root / f"{dec_idx:02d}_Thap_Ky_{dy1}_{dy2}"
        dec_dir.mkdir(parents=True, exist_ok=True)

        dec_ov = dec_dir / f"00_Tong_Quan_Thap_Ky_{dy1}_{dy2}.md"
        dec_ov.write_text(render_decade_overview_md(facts, data90, dec_idx, chunk), encoding="utf-8")
        dec_md_count += 1

        for yr in chunk:
            slug_cc = ascii_slug(yr["can_chi"])
            ym_path = dec_dir / f"Nam_{yr['year']}_{slug_cc}.md"
            ym_path.write_text(render_year_markdown(facts, data90, yr), encoding="utf-8")
            year_md_count += 1

    print(
        f"[OK] {data90['ho_ten']} ({data90['birth_year']}–{data90['end_year']}): "
        f"Đã sinh {year_md_count} tệp năm + {dec_md_count} tổng quan thập kỷ + 1 mục lục 90 năm "
        f"({year_md_count * 12} tháng) + {out_json.name}"
    )
    return {"ho_ten": data90["ho_ten"], "years": year_md_count, "decades": dec_md_count}


def main() -> int:
    parser = argparse.ArgumentParser(description="Động cơ Lưu Niên Trọn Đời 90 Năm Tất Định (Team 16 V3.0)")
    parser.add_argument("--dossier-dir", type=str, required=True, help="Thư mục bộ hồ sơ (chứa thư mục từng thành viên)")
    parser.add_argument("--current-year", type=int, default=datetime.now().year, help="Năm hiện tại để phân tách Quá khứ / Tương lai (mặc định năm hiện tại)")
    parser.add_argument("--span-years", type=int, default=90, help="Số năm trọn đời tính từ năm sinh (mặc định 90)")
    args = parser.parse_args()

    ddir = Path(args.dossier_dir).resolve()
    members = []
    if list(ddir.glob("facts_*.json")):
        members = [ddir]
    else:
        members = [sub for sub in sorted(ddir.iterdir()) if sub.is_dir() and list(sub.glob("facts_*.json"))]

    if not members:
        print(f"[LỖI] Không tìm thấy thư mục thành viên nào có facts_*.json tại {ddir}", file=sys.stderr)
        return 1

    total_years = 0
    for mdir in members:
        res = run_for_member(mdir, current_year=args.current_year, span_years=args.span_years)
        total_years += res["years"]

    print(f"[DONE] HOÀN TẤT ĐỘNG CƠ 90 NĂM CHO {len(members)} THÀNH VIÊN ({total_years} năm / {total_years * 12} tháng) — Exit code 0!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
