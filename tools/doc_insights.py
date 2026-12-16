"""Đọc chữ đã chép từ Business Suite (thu_thap_fb.py) -> bảng số liệu từng bài + tổng 30 ngày + bình luận chờ.

  py -I -X utf8 tools/doc_insights.py <thư mục lượt thu thập>      (mặc định: lượt mới nhất)

Ghi: <thư mục>/bs-noi-dung.csv, bs-tong-quan.json, bs-binh-luan.json
Nguồn số: Meta Business Suite > Thông tin chi tiết (30 ngày qua). Bảng Nội dung là số TÍCH LUỸ tới lúc chụp.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZW = {"​", ""}
LOAI = {"Thước phim", "Bài viết", "Ảnh", "Video", "Liên kết", "Tin"}
RE_NGAY = re.compile(r"^(\d{1,2}) Tháng (\d{1,2})(?:,? (\d{4}))? (\d{1,2}):(\d{2})$")
COT = ["luot_xem", "tiep_can", "nguoi_xem", "tuong_tac", "cam_xuc", "binh_luan", "chia_se", "luu",
       "click_link", "phan_hoi", "theo_doi", "tg_xem_s", "tb_xem_s", "xem_3s", "thu_nhap"]


def so(t: str):
    """'2.454' -> 2454 · '68,5K' -> 68500 · '‑‑' -> None."""
    t = (t or "").strip().replace("‑", "-")
    if not t or set(t) <= {"-"}:
        return None
    m = re.fullmatch(r"([\d.]+)(?:,(\d+))?\s*([KkMN]|Tr|triệu)?", t)
    if not m:
        return None
    nguyen = int(m.group(1).replace(".", ""))
    le = float("0." + m.group(2)) if m.group(2) else 0.0
    mul = {"K": 1e3, "k": 1e3, "N": 1e3, "M": 1e6, "Tr": 1e6, "triệu": 1e6}.get(m.group(3) or "", 1)
    return int(round((nguyen + le) * mul))


def giay(t: str):
    """'1 giờ 51 phút' / '9 phút 50 giây' / '13 giây' -> giây."""
    t = (t or "").strip()
    if not re.search(r"\d", t):
        return None
    s = 0
    for n, u in re.findall(r"(\d+)\s*(giờ|phút|giây)", t):
        s += int(n) * {"giờ": 3600, "phút": 60, "giây": 1}[u]
    return s


def doc_noi_dung(txt: str, nam: int) -> list[dict]:
    rows, seen = [], set()
    for phan in txt.split("===== CUỘN ====="):
        L = [x.strip() for x in phan.split("\n")]
        for i, x in enumerate(L):
            m = RE_NGAY.match(x)
            if not m:
                continue
            j = i - 1  # lùi qua các dòng nút bấm tới dòng loại bài
            while j > 0 and (L[j] in ZW or L[j] in ("Mở menu thả xuống", "Quảng bá", "Tăng cường bài viết",
                                                     "Tạo quảng cáo")):
                j -= 1
            page = L[j]
            k = j - 1
            if L[k] not in LOAI:  # có trang không ghi tên page
                k, page = j, ""
            loai, cap = L[k], L[k - 1]
            vals = [v for v in L[i + 1:i + 1 + 15]]
            if len(vals) < 15:
                continue
            d, mo, y, h, mi = m.groups()
            y = int(y) if y else (nam if int(mo) <= datetime.now().month else nam - 1)
            luc = datetime(y, int(mo), int(d), int(h), int(mi))
            key = (cap[:80], luc)
            if key in seen:
                continue
            seen.add(key)
            r = {"page": page, "dang_luc": luc.strftime("%Y-%m-%d %H:%M"), "loai": loai, "caption": cap}
            for c, v in zip(COT, vals):
                r[c] = giay(v) if c in ("tg_xem_s", "tb_xem_s") else (None if c == "thu_nhap" else so(v))
            r["thu_nhap"] = vals[14]
            if r["luot_xem"]:
                r["ty_le_3s"] = round((r["xem_3s"] or 0) / r["luot_xem"], 3) if r["xem_3s"] is not None else None
            rows.append(r)
    return rows


def doc_tong_quan(txt: str) -> dict:
    L = [x.strip() for x in txt.split("===== CUỘN =====")[0].split("\n")]
    out = {}
    m = re.search(r"(\d+) ngày qua: ([^\n]+)", txt)
    if m:
        out["khoang"] = m.group(0)
    for name in ("Lượt xem", "Người xem", "Lượt tương tác với nội dung", "Lượt click vào liên kết",
                 "Lượt truy cập", "Lượt theo dõi"):
        for i, x in enumerate(L):
            if x == name and i + 3 < len(L) and L[i + 2] == "Xuất":
                out[name] = so(L[i + 3])
                # chuỗi theo ngày (nếu có): dòng thời gian + dòng 'Primary'
                for j in range(i + 4, min(i + 30, len(L))):
                    if L[j].startswith("Primary"):
                        ts = [int(t) for t in L[j - 1].split("\t") if t.strip().isdigit()]
                        vs = [int(v) for v in L[j].split("\t")[1:] if v.strip().lstrip("-").isdigit()]
                        if ts and len(ts) == len(vs):
                            out[name + " theo ngày"] = {
                                datetime.fromtimestamp(t).strftime("%Y-%m-%d"): v for t, v in zip(ts, vs)}
                        break
                    if L[j] in ("Xuất",):
                        break
                break
    return out


def doc_trang_chu(txt: str) -> dict:
    """Trang chủ Business Suite: số người theo dõi + bình luận mới (để soạn trả lời, KHÔNG tự trả lời)."""
    L = [x.strip() for x in txt.split("===== CUỘN =====")[0].split("\n") if x.strip() not in ZW]
    out = {"binh_luan_moi": []}
    for i, x in enumerate(L):
        if x == "Người theo dõi trên Facebook" and i + 1 < len(L):
            out["nguoi_theo_doi"] = so(L[i + 1])
        if x == "Xem tất cả" and "binh_luan_moi" in out:
            j = i + 1
            while j + 2 < len(L) and L[j] != "Tin nhắn":
                ten, nd = L[j], L[j + 1]
                k = j + 2
                if k < len(L) and L[k].startswith("và "):
                    k += 1
                cach = L[k] if k < len(L) else ""
                out["binh_luan_moi"].append({"nguoi": ten, "noi_dung": nd, "cach_day": cach})
                j = k + 1
            break
    return out


def main() -> int:
    base = ROOT / "du-lieu" / "tu-dong"
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else sorted(p for p in base.iterdir() if p.is_dir())[-1]
    nam = int(d.name[:4]) if d.name[:4].isdigit() else datetime.now().year
    rows, tq, bl = [], {}, {}
    for f in sorted(d.glob("*-noi-dung.txt")):
        r = doc_noi_dung(f.read_text(encoding="utf-8"), nam)
        for x in r:
            x["nguon"] = f.name
        rows += r
        print(f"{f.name}: {len(r)} bài")
    for f in sorted(d.glob("*-tong-quan.txt")):
        tq[f.name.replace("-tong-quan.txt", "")] = doc_tong_quan(f.read_text(encoding="utf-8"))
    for f in sorted(d.glob("*-doi-tuong.txt")) + sorted(d.glob("*-trang-chu.txt")):
        t = f.read_text(encoding="utf-8")
        if "Người theo dõi trên Facebook" in t:
            bl[f.name.split("-doi-tuong")[0].split("-trang-chu")[0]] = doc_trang_chu(t)
    if rows:
        with (d / "bs-noi-dung.csv").open("w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    (d / "bs-tong-quan.json").write_text(json.dumps(tq, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "bs-binh-luan.json").write_text(json.dumps(bl, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Tổng: {len(rows)} bài · tổng quan {list(tq)} · trang chủ {list(bl)} -> {d}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
