#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generate Annotated 14-Palace Astrolabe Screenshots (Team 16 Visual Proof Engine)
Chụp ảnh Tinh Bàn Tử Vi 12 Cung từ Ban_Do_La_So_*_TOOL.html kèm:
  - Ảnh toàn cảnh Bắc Phái (00_Tinh_Ban_Bac_Phai_iztro.png)
  - Sao chép ảnh lá số gốc Nam Phái nếu có (00_La_So_Goc_Nam_Phai_tuvi_vn.png)
  - 14 ảnh đánh dấu riêng từng cung (12 cung địa bàn + Cung Thân + Lai Nhân Cung):
    * Khung đỏ nổi bật + Mũi tên đỏ sắc nét chỉ thẳng vào cung đang xét (không che chữ)
    * Tia nét đứt xanh dương chỉ cung Xung Chiếu (+6) và tia xanh lục chỉ 2 cung Tam Hợp (+4, +8)
    * Thanh chú giải rõ ràng phía dưới tinh bàn
"""

import argparse
import json
import re
import shutil
import sys
import unicodedata
from pathlib import Path
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ZHI_ORDER = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]

PALACE_SPECS = [
    ("01_Cung_Menh", "Mệnh", "CUNG MỆNH"),
    ("02_Cung_Phu_Mau", "Phụ Mẫu", "CUNG PHỤ MẪU"),
    ("03_Cung_Phuc_Duc", "Phúc Đức", "CUNG PHÚC ĐỨC"),
    ("04_Cung_Dien_Trach", "Điền Trạch", "CUNG ĐIỀN TRẠCH"),
    ("05_Cung_Quan_Loc", "Quan Lộc", "CUNG QUAN LỘC"),
    ("06_Cung_No_Boc", "Nô Bộc", "CUNG NÔ BỘC"),
    ("07_Cung_Thien_Di", "Thiên Di", "CUNG THIÊN DI"),
    ("08_Cung_Tat_Ach", "Tật Ách", "CUNG TẬT ÁCH"),
    ("09_Cung_Tai_Bach", "Tài Bạch", "CUNG TÀI BẠCH"),
    ("10_Cung_Tu_Tuc", "Tử Tức", "CUNG TỬ TỨC"),
    ("11_Cung_Phu_The", "Phu Thê", "CUNG PHU THÊ"),
    ("12_Cung_Huynh_De", "Huynh Đệ", "CUNG HUYNH ĐỆ"),
]

INJECT_JS = r"""
({ targetChi, oppChi, tri1Chi, tri2Chi, badgeText, subText }) => {
  // Xóa overlay cũ nếu có
  const oldWrap = document.getElementById('qa-shot-wrapper');
  const grid = document.querySelector('.astrolabe-grid');
  if (!grid) return;

  let wrapper = oldWrap;
  if (!wrapper) {
    wrapper = document.createElement('div');
    wrapper.id = 'qa-shot-wrapper';
    wrapper.style.cssText = 'position:relative; background:#050914; padding:12px; border-radius:16px;';
    grid.parentNode.insertBefore(wrapper, grid);
    wrapper.appendChild(grid);
    grid.style.marginBottom = '10px';

    const legend = document.createElement('div');
    legend.id = 'qa-legend-bar';
    legend.style.cssText = 'display:flex; justify-content:space-between; align-items:center; padding:8px 14px; background:#0f172a; border:1px solid #2c3e5a; border-radius:10px; font-size:13px; color:#e2e8f0;';
    wrapper.appendChild(legend);
  }

  // Reset mọi ô cung
  document.querySelectorAll('.palace-cell').forEach(el => {
    el.style.border = '1px solid #2c3e5a';
    el.style.boxShadow = 'none';
    el.style.background = '#162033';
    el.style.opacity = targetChi ? '0.68' : '1';
  });

  const oldSvg = document.getElementById('qa-arrow-svg');
  if (oldSvg) oldSvg.remove();

  const legend = document.getElementById('qa-legend-bar');
  if (!targetChi) {
    legend.innerHTML = '<div><b style="color:#f59e0b;">TINH BÀN TỔNG QUAN 12 CUNG (BẮC PHÁI — IZTRO-PY)</b></div><div style="color:#94a3b8;font-size:12px;">Đối chiếu trực tiếp Tọa Thủ · Tam Phương Tứ Chính · Giáp Cung</div>';
    return;
  }

  const targetEl = document.getElementById('cell-' + targetChi);
  const oppEl = document.getElementById('cell-' + oppChi);
  const tri1El = document.getElementById('cell-' + tri1Chi);
  const tri2El = document.getElementById('cell-' + tri2Chi);
  const centerEl = document.querySelector('.center-palace');

  if (targetEl) {
    targetEl.style.opacity = '1';
    targetEl.style.border = '3.5px solid #ef4444';
    targetEl.style.background = 'linear-gradient(155deg, #2a1829, #1b2238)';
    targetEl.style.boxShadow = '0 0 22px rgba(239, 68, 68, 0.72), inset 0 0 14px rgba(239, 68, 68, 0.22)';
  }
  if (oppEl) {
    oppEl.style.opacity = '0.96';
    oppEl.style.border = '2.5px dashed #38bdf8';
    oppEl.style.boxShadow = '0 0 12px rgba(56, 189, 248, 0.42)';
  }
  [tri1El, tri2El].forEach(el => {
    if (el) {
      el.style.opacity = '0.96';
      el.style.border = '2.5px dashed #10b981';
      el.style.boxShadow = '0 0 12px rgba(16, 185, 129, 0.38)';
    }
  });

  legend.innerHTML = `
    <div style="display:flex;align-items:center;gap:14px;">
      <span style="display:inline-flex;align-items:center;gap:6px;"><span style="width:14px;height:14px;border-radius:3px;background:#ef4444;display:inline-block;"></span><b style="color:#fca5a5;">${badgeText}</b></span>
      <span style="color:#cbd5e1;font-size:12.5px;">${subText}</span>
    </div>
    <div style="display:flex;align-items:center;gap:14px;font-size:12px;">
      <span style="color:#38bdf8;">┅ Xung chiếu (${oppChi})</span>
      <span style="color:#34d399;">┅ Tam hợp (${tri1Chi}, ${tri2Chi})</span>
    </div>
  `;

  // Vẽ SVG mũi tên chuẩn từng pixel không che chữ trong ô cung đang xét
  const wRect = wrapper.getBoundingClientRect();
  const cRect = centerEl.getBoundingClientRect();
  const tRect = targetEl.getBoundingClientRect();

  const rel = (r) => ({
    l: r.left - wRect.left,
    r: r.right - wRect.left,
    t: r.top - wRect.top,
    b: r.bottom - wRect.top,
    cx: (r.left + r.right) / 2 - wRect.left,
    cy: (r.top + r.bottom) / 2 - wRect.top,
  });

  const C = rel(cRect);
  const T = rel(tRect);

  // Tìm điểm mép gần nhất trên ô target (hướng quay về tâm center-palace) để đầu mũi tên chỉ đúng mép, KHÔNG đè chữ!
  function edgePointToward(box, fromX, fromY, pad = 4) {
    const dx = box.cx - fromX;
    const dy = box.cy - fromY;
    const hw = (box.r - box.l) / 2 + pad;
    const hh = (box.b - box.t) / 2 + pad;
    const scale = Math.min(hw / (Math.abs(dx) || 0.001), hh / (Math.abs(dy) || 0.001));
    return { x: box.cx - dx * scale, y: box.cy - dy * scale };
  }

  // Điểm xuất phát mũi tên đỏ gọn sắc nét nằm trong vùng lề đệm (gutter) — TUYỆT ĐỐI KHÔNG che chữ Thiên Bàn giữa!
  const dxRaw = T.cx - C.cx;
  const dyRaw = T.cy - C.cy;
  const isHoriz = Math.abs(dxRaw) > Math.abs(dyRaw) * 1.15;
  const tip = edgePointToward(T, C.cx, C.cy, isHoriz ? -6 : -2);
  const dx = tip.x - C.cx;
  const dy = tip.y - C.cy;
  const dist = Math.hypot(dx, dy) || 1;
  const arrowLen = isHoriz ? 18 : Math.min(28, dist * 0.14);
  const startX = tip.x - (dx / dist) * arrowLen;
  const startY = tip.y - (dy / dist) * arrowLen;

  // Điểm tia Tam Phương Tứ Chính (chỉ vẽ tia mảnh xuyên vùng thiên bàn giữa 2 mép gần nhau)
  const makeRay = (srcEl, color) => {
    if (!srcEl) return '';
    const S = rel(srcEl.getBoundingClientRect());
    const p1 = edgePointToward(S, T.cx, T.cy, 2);
    const p2 = edgePointToward(T, S.cx, S.cy, 6);
    return `<line x1="${p1.x.toFixed(1)}" y1="${p1.y.toFixed(1)}" x2="${p2.x.toFixed(1)}" y2="${p2.y.toFixed(1)}" stroke="${color}" stroke-width="2" stroke-dasharray="7,5" opacity="0.62" marker-end="url(#arrow-${color.replace('#','')})" />`;
  };

  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.id = 'qa-arrow-svg';
  svg.setAttribute('width', wRect.width);
  svg.setAttribute('height', wRect.height);
  svg.style.cssText = 'position:absolute;top:0;left:0;pointer-events:none;z-index:50;';

  svg.innerHTML = `
    <defs>
      <marker id="arrow-red" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse">
        <path d="M 0 1 L 12 6 L 0 11 z" fill="#ef4444" stroke="#ffffff" stroke-width="0.8" />
      </marker>
      <marker id="arrow-38bdf8" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#38bdf8" />
      </marker>
      <marker id="arrow-10b981" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
        <path d="M 0 1 L 10 5 L 0 9 z" fill="#10b981" />
      </marker>
      <filter id="red-glow" x="-20%" y="-20%" width="140%" height="140%">
        <feDropShadow dx="0" dy="2" stdDeviation="2.5" flood-color="#000000" flood-opacity="0.8" />
      </filter>
    </defs>
    ${makeRay(oppEl, '#38bdf8')}
    ${makeRay(tri1El, '#10b981')}
    ${makeRay(tri2El, '#10b981')}
    <line x1="${startX.toFixed(1)}" y1="${startY.toFixed(1)}" x2="${tip.x.toFixed(1)}" y2="${tip.y.toFixed(1)}"
          stroke="#ffffff" stroke-width="6.5" stroke-linecap="round" opacity="0.92" filter="url(#red-glow)" />
    <line x1="${startX.toFixed(1)}" y1="${startY.toFixed(1)}" x2="${tip.x.toFixed(1)}" y2="${tip.y.toFixed(1)}"
          stroke="#ef4444" stroke-width="3.8" stroke-linecap="round" marker-end="url(#arrow-red)" />
    <circle cx="${startX.toFixed(1)}" cy="${startY.toFixed(1)}" r="4" fill="#ef4444" stroke="#ffffff" stroke-width="1.6" />
  `;
  wrapper.appendChild(svg);
}
"""


def render_member_screenshots(member_dir: Path, nam_phai_png: Path | None = None) -> list[Path]:
    fact_files = list(member_dir.glob("facts_*.json"))
    html_files = list(member_dir.glob("Ban_Do_La_So_*_TOOL.html"))
    if not fact_files or not html_files:
        raise FileNotFoundError(f"Thiếu facts_*.json hoặc Ban_Do_La_So_*_TOOL.html trong {member_dir}")

    facts = json.loads(fact_files[0].read_text(encoding="utf-8"))
    html_path = html_files[0].resolve()
    assets_dir = member_dir / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    generated: list[Path] = []

    # Copy ảnh lá số gốc Nam Phái nếu được cung cấp
    if nam_phai_png and nam_phai_png.is_file():
        dst_np = assets_dir / "00_La_So_Goc_Nam_Phai_tuvi_vn.png"
        shutil.copy2(nam_phai_png, dst_np)
        generated.append(dst_np)

    palaces = facts["tuvi"]["palaces"]
    name_to_chi = {p["name"]: chi for chi, p in palaces.items()}
    than_chi = facts["tuvi"]["than_chi"]
    lnc_chi = next((chi for chi, p in palaces.items() if p.get("is_lai_nhan")), None)

    shots = []
    # 00: Ảnh tổng quan sạch
    shots.append(("00_Tinh_Ban_Bac_Phai_iztro", None, "", ""))
    # 01..12: 12 cung địa bàn
    for fname, cname, label in PALACE_SPECS:
        chi = name_to_chi[cname]
        pal = palaces[chi]
        shots.append((fname, chi, f"ĐANG XÉT: {label} ({pal['can']} {chi})", f"Tọa thủ: {', '.join(pal['chinh_tinh']) if pal['chinh_tinh'] else 'Vô chính diệu'}"))
    # 13: Cung Thân
    pal_t = palaces[than_chi]
    shots.append((
        "13_Cung_Than",
        than_chi,
        f"CUNG THÂN CƯ {pal_t['name'].upper()} ({pal_t['can']} {than_chi})",
        f"Trọng tâm hậu vận · Tọa thủ: {', '.join(pal_t['chinh_tinh']) if pal_t['chinh_tinh'] else 'Vô chính diệu'}",
    ))
    # 14: Lai Nhân Cung
    if lnc_chi:
        pal_l = palaces[lnc_chi]
        shots.append((
            "14_Lai_Nhan_Cung",
            lnc_chi,
            f"LAI NHÂN CUNG: {pal_l['name'].upper()} ({pal_l['can']} {lnc_chi})",
            f"Gốc nhân quả tiền kiếp (Bắc phái) · Tọa thủ: {', '.join(pal_l['chinh_tinh']) if pal_l['chinh_tinh'] else 'Vô chính diệu'}",
        ))

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 1100}, device_scale_factor=1.4)
        page.goto(html_path.as_uri(), wait_until="load")

        for fname, chi, badge, sub in shots:
            if chi is None:
                page.evaluate(INJECT_JS, {"targetChi": None, "oppChi": None, "tri1Chi": None, "tri2Chi": None, "badgeText": "", "subText": ""})
            else:
                idx = ZHI_ORDER.index(chi)
                opp = ZHI_ORDER[(idx + 6) % 12]
                tri1 = ZHI_ORDER[(idx + 4) % 12]
                tri2 = ZHI_ORDER[(idx + 8) % 12]
                page.evaluate(INJECT_JS, {
                    "targetChi": chi,
                    "oppChi": opp,
                    "tri1Chi": tri1,
                    "tri2Chi": tri2,
                    "badgeText": badge,
                    "subText": sub,
                })
            out_png = assets_dir / f"{fname}.png"
            page.locator("#qa-shot-wrapper").screenshot(path=str(out_png))
            generated.append(out_png)

        browser.close()

    print(f"[OK] {facts['profile']['ho_ten']}: Đã tạo {len(generated)} ảnh lá số tại {assets_dir}")
    return generated


def _norm_ascii(text: str) -> str:
    clean = text.replace("Đ", "D").replace("đ", "d")
    ascii_str = unicodedata.normalize("NFKD", clean).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", " ", ascii_str).strip()


def _match_nam_phai_png(member_dir: Path, nam_phai_files: list[Path]) -> Path | None:
    """Tự động khớp ảnh lá số gốc Nam Phái (*.png) với thư mục thành viên theo slug/họ tên (không hardcode tên riêng)."""
    if not nam_phai_files:
        return None
    candidates: list[str] = [member_dir.name]
    fact_files = list(member_dir.glob("facts_*.json"))
    if fact_files:
        try:
            facts = json.loads(fact_files[0].read_text(encoding="utf-8"))
            for val in (facts.get("id"), facts.get("profile", {}).get("ho_ten")):
                if isinstance(val, str) and val.strip():
                    candidates.append(val.strip())
        except Exception:
            pass

    norm_candidates = [_norm_ascii(c) for c in candidates if _norm_ascii(c)]
    if not norm_candidates:
        return None

    best_file: Path | None = None
    best_score = 0
    for f in nam_phai_files:
        f_norm = _norm_ascii(f.stem)
        f_compact = f_norm.replace(" ", "")
        f_tokens = f_norm.split()
        f_token_set = set(f_tokens)
        score = 0
        for cand in norm_candidates:
            c_compact = cand.replace(" ", "")
            c_tokens = cand.split()
            if c_compact and c_compact in f_compact:
                score = max(score, 100 + len(c_compact))
            elif c_tokens:
                given = c_tokens[-1]
                overlap = len(set(c_tokens) & f_token_set)
                if len(given) >= 2 and given in f_token_set:
                    score = max(score, 50 + overlap * 10)
                elif overlap >= 2:
                    score = max(score, 30 + overlap * 10)
        if score > best_score:
            best_score = score
            best_file = f
    return best_file if best_score >= 50 else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Chụp ảnh Tinh Bàn Tử Vi 14 cung có mũi tên chỉ cung & Tam Phương Tứ Chính")
    parser.add_argument("--member-dir", type=str, help="Thư mục 1 thành viên chứa facts_*.json và Ban_Do_La_So_*_TOOL.html")
    parser.add_argument("--dossier-dir", type=str, help="Thư mục gốc gia đình chứa các thư mục con của từng thành viên")
    parser.add_argument("--nam-phai-dir", type=str, help="Thư mục tùy chọn chứa ảnh lá số gốc Nam Phái (tuvi.vn)")
    args = parser.parse_args()

    nam_phai_files: list[Path] = []
    if args.nam_phai_dir:
        npd = Path(args.nam_phai_dir)
        if npd.is_dir():
            nam_phai_files = sorted(npd.glob("*.png"))

    if args.member_dir:
        mdir = Path(args.member_dir).resolve()
        render_member_screenshots(mdir, _match_nam_phai_png(mdir, nam_phai_files))
    elif args.dossier_dir:
        ddir = Path(args.dossier_dir).resolve()
        for sub in sorted(ddir.iterdir()):
            if sub.is_dir() and list(sub.glob("facts_*.json")):
                render_member_screenshots(sub, _match_nam_phai_png(sub, nam_phai_files))
    else:
        parser.error("Cần truyền --member-dir hoặc --dossier-dir.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
