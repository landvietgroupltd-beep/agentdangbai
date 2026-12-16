"""Kho hook (15/12/2026) – học từ số thật, không chép.

Từ 1 lượt thu số (`du-lieu/tu-dong/<lượt>/`):
  - bài của mình: bs-noi-dung-noi.csv (Business Suite đã ghép lịch sử đăng) + kịch bản Studio (CHỈ ĐỌC)
    -> lời 3 giây đầu (cảnh 1), hình cảnh 1, chữ thumbnail, câu đầu caption
  - đối thủ: dt-*-reels.json (tiêu đề/mô tả reel + lượt xem) – chỉ để học CÔNG THỨC, không chép lời
Tính x_trung_vị theo từng page (chỉ bài đã đăng > 48 giờ lúc lấy số), gắn nhãn thắng (≥1,5) / thua (≤0,5),
phân loại hook theo 4 loại: tò mò · nỗi đau · con số · ngược đời (một hook có thể nhiều loại).

Ghi/cập nhật `du-lieu/kho-hook.csv` (khoá = nguồn + mã bài; lượt sau ghi đè số mới hơn).
Chạy: python -I -X utf8 tools/kho_hook.py du-lieu/tu-dong/20261214_1608
"""
from __future__ import annotations

import csv
import json
import re
import statistics
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDIO = Path(r"D:\Làm video AI\Làm video AI")
OUT = ROOT / "du-lieu" / "kho-hook.csv"

LOAI = [  # (tên, regex) – thứ tự = độ ưu tiên khi chọn loại chính
    ("ngược đời", r"\b(đừng|lạ là|chưa chắc|không phải|tưởng|ai ngờ|ngược|sai lầm|nhầm|càng .* càng)\b"),
    ("con số", r"\d|\b(một nửa|nửa bao|gấp đôi|cả tạ|cả trăm|cả chục|trăm nghìn|triệu)\b"),
    ("nỗi đau", r"\b(xót|tiếc|mất|chết|còi|sụt|hụt|thiu|thối|nhũn|ốm|bệnh|tốn|lỗ|đổ bỏ|đổ đi|chê|bỏ ăn|gầy|ỉa|tiêu chảy|rét)\b"),
    ("tò mò", r"\?|\b(bí|1 việc|một việc|1 thứ|một thứ|thứ này|mồi|chỉ cần|ít ai|đáp án|lạ)\b"),
]
COT = ["nguon", "ma", "page", "dang_luc", "do_dai", "luot_xem", "x_trung_vi", "nhom", "ty_le_3s", "ty_le_xem",
       "theo_doi", "chia_se", "binh_luan", "loai_chinh", "cac_loai", "hook_loi", "hook_hinh", "chu_thumb",
       "cau_dau_caption", "lay_luc"]


def phan_loai(*texts: str) -> list[str]:
    s = " ".join(t for t in texts if t).lower()
    return [ten for ten, rx in LOAI if re.search(rx, s)]


def cau_dau(s: str) -> str:
    s = (s or "").strip()
    m = re.split(r"(?<=[!?.…])\s", s, maxsplit=1)
    return m[0][:200]


def fnum(x) -> float:
    try:
        return float(str(x).replace(",", "."))
    except (TypeError, ValueError):
        return 0.0


def ke_hoach(ma: str) -> dict:
    """Kịch bản Studio (chỉ đọc) theo mã 4 ký tự cuối tên ý tưởng."""
    if not ma:
        return {}
    fs = sorted((STUDIO / "kich-ban").glob(f"*-{ma}.json"))
    if not fs:
        return {}
    try:
        j = json.loads(fs[-1].read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    sc = (j.get("scenes") or [{}])[0]
    parts = sc.get("parts") or {}
    return {"hook_loi": (parts.get("dialogue") or "").strip(), "hook_hinh": (sc.get("title") or "").strip(),
            "chu_thumb": ((j.get("thumbnail") or {}).get("text") or "").strip()}


def gio_lay(dir_: Path) -> datetime:
    try:
        return datetime.strptime(dir_.name[:13], "%Y%m%d_%H%M")
    except ValueError:
        return datetime.now()


def nhan(x: float) -> str:
    return "thắng" if x >= 1.5 else ("thua" if x <= 0.5 else "giữa")


def bai_minh(dir_: Path, luc: datetime) -> list[dict]:
    f = dir_ / "bs-noi-dung-noi.csv"
    if not f.exists():
        return []
    rows = list(csv.DictReader(f.open(encoding="utf-8-sig")))
    cu = []
    for r in rows:
        try:
            t = datetime.strptime(r["dang_luc"], "%Y-%m-%d %H:%M")
        except (KeyError, ValueError):
            continue
        r["_t"] = t
        if luc - t >= timedelta(hours=48):
            cu.append(r)
    med = {}
    for p in {r["page"] for r in cu}:
        v = [fnum(r["luot_xem"]) for r in cu if r["page"] == p]
        med[p] = statistics.median(v) if v else 0
    out = []
    for r in cu:
        m = med.get(r["page"]) or 1
        x = fnum(r["luot_xem"]) / m
        kh = ke_hoach(r.get("ma", ""))
        cap = cau_dau(r.get("caption", ""))
        loai = phan_loai(kh.get("hook_loi", ""), cap)
        out.append({"nguon": "minh", "ma": r.get("ma") or r["dang_luc"], "page": r["page"], "dang_luc": r["dang_luc"],
                    "do_dai": r.get("do_dai", ""), "luot_xem": int(fnum(r["luot_xem"])), "x_trung_vi": round(x, 2),
                    "nhom": nhan(x), "ty_le_3s": r.get("ty_le_3s", ""), "ty_le_xem": r.get("ty_le_xem", ""),
                    "theo_doi": r.get("theo_doi", ""), "chia_se": r.get("chia_se", ""),
                    "binh_luan": r.get("binh_luan", ""), "loai_chinh": loai[0] if loai else "khác",
                    "cac_loai": "|".join(loai), "hook_loi": kh.get("hook_loi", ""),
                    "hook_hinh": kh.get("hook_hinh", ""), "chu_thumb": kh.get("chu_thumb", ""),
                    "cau_dau_caption": cap, "lay_luc": luc.strftime("%Y-%m-%d %H:%M")})
    return out


def bai_doi_thu(dir_: Path, luc: datetime) -> list[dict]:
    out = []
    for f in sorted(dir_.glob("dt-*-reels.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        reels = [r for r in j.get("reels") or [] if r.get("views")]
        if not reels:
            continue
        m = statistics.median(r["views"] for r in reels) or 1
        for r in reels:
            x = r["views"] / m
            if 0.5 < x < 1.5:
                continue  # chỉ giữ bài thắng/thua rõ để học
            t = (r.get("description") or r.get("title") or "").split(" | ")[0]
            loai = phan_loai(t)
            ts = datetime.fromtimestamp(r["timestamp"]).strftime("%Y-%m-%d %H:%M") if r.get("timestamp") else ""
            out.append({"nguon": f.stem.replace("-reels", ""), "ma": r.get("id", ""), "page": j.get("title") or j["ten"],
                        "dang_luc": ts, "do_dai": r.get("duration", ""), "luot_xem": r["views"],
                        "x_trung_vi": round(x, 2), "nhom": nhan(x), "loai_chinh": loai[0] if loai else "khác",
                        "cac_loai": "|".join(loai), "cau_dau_caption": cau_dau(t),
                        "lay_luc": luc.strftime("%Y-%m-%d %H:%M")})
    return out


def tom_tat(rows: list[dict]) -> str:
    """Bảng: mỗi loại hook – số bài thắng/thua và trung vị x (chỉ bài của mình)."""
    mine = [r for r in rows if r["nguon"] == "minh"]
    lines = ["loai | n | thang | thua | trung_vi_x"]
    for ten, _ in LOAI + [("khác", "")]:
        g = [r for r in mine if ten in (r["cac_loai"].split("|") if r["cac_loai"] else ["khác"])]
        if g:
            lines.append(f"{ten} | {len(g)} | {sum(r['nhom'] == 'thắng' for r in g)} | "
                         f"{sum(r['nhom'] == 'thua' for r in g)} | {statistics.median(r['x_trung_vi'] for r in g):.2f}")
    return "\n".join(lines)


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    dir_ = Path(sys.argv[1])
    if not dir_.is_absolute():
        dir_ = ROOT / dir_
    luc = gio_lay(dir_)
    moi = bai_minh(dir_, luc) + bai_doi_thu(dir_, luc)
    cu = list(csv.DictReader(OUT.open(encoding="utf-8-sig"))) if OUT.exists() else []
    khoa = {(r["nguon"], r["ma"]) for r in moi}
    gop = [r for r in cu if (r["nguon"], r["ma"]) not in khoa] + moi
    gop.sort(key=lambda r: (r["nguon"] != "minh", r["page"], -fnum(r["x_trung_vi"])))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COT, extrasaction="ignore")
        w.writeheader()
        w.writerows(gop)
    print(f"Kho hook: {len(gop)} dòng ({len(moi)} từ lượt {dir_.name}) -> {OUT}")
    print(tom_tat(gop))
    return 0


if __name__ == "__main__":
    sys.exit(main())
