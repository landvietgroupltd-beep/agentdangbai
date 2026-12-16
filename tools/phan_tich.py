"""Phân tích số liệu reel đã thu thập (Agent Quản lý Kênh, 14/12/2026). KHÔNG dùng trình duyệt.

Đọc du-lieu/tu-dong/<giờ>/*-reels.json (tab Reels + yt-dlp) + du-lieu/lich-su-dang-*.csv (Studio Video)
-> du-lieu/reels-<giờ>.csv + bao-cao/so-lieu-<giờ>.md (trung vị, x_trung_vị, độ dài, giờ đăng, trước/sau 09/12, đối thủ).

  py -I -X utf8 tools/phan_tich.py [du-lieu/tu-dong/<giờ>]   (mặc định: lần thu thập mới nhất)
"""
from __future__ import annotations

import csv
import json
import re
import statistics as st
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VN = timezone(timedelta(hours=7))
OWN = {"heo-khoe": "Heo Khỏe Mỗi Ngày", "nai-khoe": "Thu Thảo - Nái Khỏe Con Đông", "co-lai": "Nuôi Heo Có Lãi",
       # 3 page người nói (từ 15/12); tên đúng như config Studio
       "bi-kip": "Thu Thảo - Bí Kíp Chuồng Heo", "meo-nho": "Thu Thảo - Mẹo Nhỏ Lợi Lớn",
       "meo-365": "Thu Thảo - 365 Mẹo Chăn Nuôi"}


def num(t: str) -> int:
    t = (t or "").strip().lower().replace(",", ".")
    m = re.match(r"([\d.]+)\s*(triệu|tr|m|k|n|nghìn|ngàn)?", t)
    if not m:
        return 0
    try:
        n = float(m.group(1)) if m.group(2) else float(m.group(1).replace(".", ""))
    except ValueError:
        return 0
    return int(n * {"triệu": 1e6, "tr": 1e6, "m": 1e6, "k": 1e3, "n": 1e3, "nghìn": 1e3, "ngàn": 1e3}.get(m.group(2) or "", 1))


def reactions(title: str) -> int | None:
    m = re.search(r"([\d.,]+\s*[KkMm]?)\s*(reactions|cảm xúc)", title or "")
    return num(m.group(1)) if m else None


def caption(r: dict) -> str:
    t = r.get("title") or ""
    return t.split("|", 1)[1].strip() if "|" in t else (r.get("description") or t)


def med(xs):
    xs = [x for x in xs if x is not None]
    return st.median(xs) if xs else None


def load(dir_: Path):
    rows = []
    for f in sorted(dir_.glob("*-reels.json")):
        rec = json.loads(f.read_text(encoding="utf-8-sig"))
        ten = rec["ten"]
        for r in rec["reels"]:
            ts = r.get("timestamp")
            dt = datetime.fromtimestamp(ts, VN) if ts else None
            rows.append({
                "kenh": ten, "own": ten in OWN, "id": r["id"], "url": r["url"], "views": r.get("views") or 0,
                "reactions": reactions(r.get("title")), "duration": r.get("duration"),
                "dang_luc": dt.strftime("%Y-%m-%d %H:%M") if dt else "", "gio": dt.hour if dt else None,
                "ngay": dt.date().isoformat() if dt else "", "caption": caption(r)[:160],
            })
    return rows


def match_jobs(rows):
    """Nối reel của kênh mình với việc Studio Video theo trang + giờ đăng (±40 phút) + chữ đầu caption."""
    files = sorted((ROOT / "du-lieu").glob("lich-su-dang-*.csv"))
    if not files:
        return
    hist = list(csv.DictReader(files[-1].open(encoding="utf-8-sig")))
    pairs = []                                   # (điểm, reel, việc) – gán 1-1, điểm nhỏ trước
    for i, r in enumerate(rows):
        if not r["own"] or not r["dang_luc"]:
            continue
        t = datetime.strptime(r["dang_luc"], "%Y-%m-%d %H:%M")
        for j, h in enumerate(hist):
            if h["page"] != OWN[r["kenh"]]:
                continue
            d = abs((datetime.strptime(h["dang_luc"], "%Y-%m-%d %H:%M") - t).total_seconds())
            head = (h["dong_dau_caption"] or "")[:25]
            same = bool(head) and head in r["caption"]
            if d <= 2400 or same:
                pairs.append((d - (100000 if same else 0), i, j))
    used_r, used_h = set(), set()
    for _, i, j in sorted(pairs):
        if i in used_r or j in used_h:
            continue
        used_r.add(i)
        used_h.add(j)
        rows[i]["ma"], rows[i]["chu_de"] = hist[j]["ma"], hist[j]["chu_de"]


def bucket_len(d):
    if d is None:
        return "?"
    return "≤20s" if d <= 20 else "20–30s" if d <= 30 else "30–45s" if d <= 45 else ">45s"


def bucket_hour(h):
    if h is None:
        return "?"
    return "05–09" if 5 <= h < 9 else "09–12" if h < 12 else "12–15" if h < 15 else "15–19" if h < 19 else "19–23" if h < 23 else "23–05"


def table(rows, key, label, vals="views"):
    groups = {}
    for r in rows:
        groups.setdefault(key(r), []).append(r)
    out = [f"| {label} | Số reel | Trung vị view | x_trung_vị (trung vị) |", "|---|---|---|---|"]
    for k in sorted(groups):
        g = groups[k]
        out.append(f"| {k} | {len(g)} | {med([x[vals] for x in g]):,.0f} | {med([x.get('x') for x in g]) or 0:.2f} |")
    return "\n".join(out)


def fnum(x):
    try:
        return float(x) if x not in ("", None) else None
    except ValueError:
        return None


def bs_section(dir_: Path) -> list[str]:
    """Số Business Suite từng bài (doc_insights.py) + độ dài video (lịch sử Studio) -> giữ 3s, xem TB, follow/1.000."""
    f = dir_ / "bs-noi-dung.csv"
    if not f.exists():
        return []
    bs = list(csv.DictReader(f.open(encoding="utf-8-sig")))
    files = sorted((ROOT / "du-lieu").glob("lich-su-dang-*.csv"))
    hist = list(csv.DictReader(files[-1].open(encoding="utf-8-sig"))) if files else []
    used = set()
    for r in bs:
        t = datetime.strptime(r["dang_luc"], "%Y-%m-%d %H:%M")
        best = None
        for j, h in enumerate(hist):
            if j in used or h["page"] != r["page"]:
                continue
            d = abs((datetime.strptime(h["dang_luc"], "%Y-%m-%d %H:%M") - t).total_seconds())
            if d <= 900 and (best is None or d < best[0]):
                best = (d, j)
        if best:
            used.add(best[1])
            h = hist[best[1]]
            r["ma"], r["chu_de"], r["do_dai"] = h["ma"], h["chu_de"], fnum(h["do_dai_giay"])
        for k in ("luot_xem", "nguoi_xem", "xem_3s", "tb_xem_s", "theo_doi", "luu", "chia_se", "binh_luan", "cam_xuc",
                  "ty_le_3s"):
            r[k] = fnum(r.get(k))
        r["ty_le_xem"] = round(r["tb_xem_s"] / r["do_dai"], 2) if r.get("do_dai") and r["tb_xem_s"] is not None else None
    cut = (datetime.now() - timedelta(hours=48)).strftime("%Y-%m-%d %H:%M")
    ok = [r for r in bs if r["dang_luc"] < cut and r["luot_xem"]]
    md = ["", "## 8. Business Suite: chất lượng từng bài (bài đăng trước 48 giờ)", "",
          f"Nguồn: Meta Business Suite > Thông tin chi tiết > Nội dung, chép lúc {dir_.name}. {len(ok)}/{len(bs)} bài đủ 48 giờ. "
          "Giữ 3s = lượt xem ≥3 giây / lượt xem. Xem TB = thời gian phát trung bình; tỷ lệ xem = xem TB / độ dài video.", "",
          "| Kênh | Bài | Trung vị view | Giữ 3s (trung vị) | Xem TB (trung vị) | Tỷ lệ xem | Follow/1.000 view | Lưu/1.000 | Chia sẻ/1.000 | Bình luận/1.000 |",
          "|---|---|---|---|---|---|---|---|---|---|"]

    def per1k(g, k):
        v = sum(x["luot_xem"] for x in g)
        return sum(x[k] or 0 for x in g) * 1000 / v if v else 0

    pages = sorted({r["page"] for r in ok})
    for p in pages + ["TOÀN HỆ"]:
        g = ok if p == "TOÀN HỆ" else [r for r in ok if r["page"] == p]
        if not g:
            continue
        md.append(f"| {p} | {len(g)} | {med([x['luot_xem'] for x in g]):,.0f} | {med([x['ty_le_3s'] for x in g]) or 0:.0%} | "
                  f"{med([x['tb_xem_s'] for x in g]) or 0:.0f}s | {med([x['ty_le_xem'] for x in g]) or 0:.0%} | "
                  f"{per1k(g, 'theo_doi'):.1f} | {per1k(g, 'luu'):.1f} | {per1k(g, 'chia_se'):.1f} | {per1k(g, 'binh_luan'):.1f} |")
    md += ["", "**Theo độ dài video (toàn hệ)**", "",
           "| Độ dài | Bài | Trung vị view | Giữ 3s | Xem TB | Tỷ lệ xem | Follow/1.000 view |", "|---|---|---|---|---|---|---|"]
    for b in ("≤20s", "20–30s", "30–45s", ">45s", "?"):
        g = [r for r in ok if bucket_len(r.get("do_dai")) == b]
        if g:
            md.append(f"| {b} | {len(g)} | {med([x['luot_xem'] for x in g]):,.0f} | {med([x['ty_le_3s'] for x in g]) or 0:.0%} | "
                      f"{med([x['tb_xem_s'] for x in g]) or 0:.0f}s | {med([x['ty_le_xem'] for x in g]) or 0:.0%} | "
                      f"{per1k(g, 'theo_doi'):.1f} |")
    md += ["", "**12 bài nhiều view nhất**", "",
           "| Kênh | Đăng lúc | Mã | View | Giữ 3s | Xem TB / độ dài | Follow | Lưu | Caption |", "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(ok, key=lambda r: -r["luot_xem"])[:12]:
        md.append(f"| {r['page'][:14]} | {r['dang_luc']} | {r.get('ma', '')} | {r['luot_xem']:,.0f} | {r['ty_le_3s'] or 0:.0%} | "
                  f"{r['tb_xem_s'] or 0:.0f}s / {r.get('do_dai') or 0:.0f}s | {r['theo_doi'] or 0:.0f} | {r['luu'] or 0:.0f} | "
                  f"{r['caption'][:60]} |")
    out = dir_ / "bs-noi-dung-noi.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(bs[0].keys()) + [k for k in ("ma", "chu_de", "do_dai", "ty_le_xem")
                                                                   if k not in bs[0]], extrasaction="ignore")
        w.writeheader()
        w.writerows(bs)
    return md


def main() -> int:
    base = ROOT / "du-lieu" / "tu-dong"
    dir_ = Path(sys.argv[1]) if len(sys.argv) > 1 else max((p for p in base.iterdir() if p.is_dir()), default=None)
    if not dir_ or not list(dir_.glob("*-reels.json")):
        print("Chưa có dữ liệu reels.")
        return 1
    rows = load(dir_)
    match_jobs(rows)
    by = {}
    for r in rows:
        by.setdefault(r["kenh"], []).append(r)
    for k, g in by.items():                      # x_trung_vị theo trung vị của chính kênh
        m = med([x["views"] for x in g]) or 1
        for x in g:
            x["x"] = round(x["views"] / m, 2)
            x["re_per_1k"] = round(x["reactions"] * 1000 / x["views"], 1) if x["reactions"] and x["views"] else None
    stamp = dir_.name
    out_csv = ROOT / "du-lieu" / f"reels-{stamp}.csv"
    cols = ["kenh", "dang_luc", "ma", "chu_de", "views", "x", "reactions", "re_per_1k", "duration", "gio", "caption", "url"]
    with out_csv.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in sorted(rows, key=lambda r: (r["kenh"], r["dang_luc"])):
            w.writerow(r)

    md = [f"# Số liệu reel – lấy lúc {stamp}", "",
          "Nguồn: tab Reels (lượt xem làm tròn, ví dụ \"7,3K\") + yt-dlp (giờ đăng, độ dài, cảm xúc). "
          "Reel đăng < 72 giờ chưa ổn định. Số này KHÔNG thay được Business Suite (giữ 3s, xem hết, follow).", ""]
    md += ["## 1. Tổng quan", "", "| Kênh | Reel | Trung vị view | Cao nhất | Tổng view | Trung vị độ dài | Cảm xúc/1.000 view |",
           "|---|---|---|---|---|---|---|"]
    for k, g in by.items():
        md.append(f"| {OWN.get(k, k)} | {len(g)} | {med([x['views'] for x in g]):,.0f} | {max(x['views'] for x in g):,} | "
                  f"{sum(x['views'] for x in g):,} | {med([x['duration'] for x in g]) or 0:.0f}s | "
                  f"{med([x['re_per_1k'] for x in g]) or 0:.1f} |")
    own = [r for r in rows if r["own"]]
    if own:
        md += ["", "## 2. Kênh mình: theo độ dài", "", table(own, lambda r: bucket_len(r["duration"]), "Độ dài"),
               "", "## 3. Kênh mình: theo giờ đăng", "", table(own, lambda r: bucket_hour(r["gio"]), "Giờ đăng"),
               "", "## 4. Kênh mình: theo ngày", "", table(own, lambda r: r["ngay"] or "?", "Ngày"),
               "", "## 5. Kênh mình: trước / từ 09/12", "",
               table(own, lambda r: f"{OWN[r['kenh']]} · {'trước 09/12' if r['ngay'] and r['ngay'] < '2026-12-09' else 'từ 09/12'}", "Nhóm")]
        md += ["", "## 6. Top 10 / đáy 10 (toàn hệ, bỏ reel < 72 giờ)", ""]
        cut = (datetime.now(VN) - timedelta(hours=72)).strftime("%Y-%m-%d %H:%M")
        ok = [r for r in own if r["dang_luc"] and r["dang_luc"] < cut]
        for name, part in (("Top 10", sorted(ok, key=lambda r: -r["x"])[:10]), ("Đáy 10", sorted(ok, key=lambda r: r["x"])[:10])):
            md += [f"**{name}**", "", "| Kênh | Đăng lúc | Mã | View | x | Độ dài | Caption |", "|---|---|---|---|---|---|---|"]
            md += [f"| {OWN[r['kenh']][:14]} | {r['dang_luc']} | {r.get('ma', '')} | {r['views']:,} | {r['x']} | "
                   f"{(r['duration'] or 0):.0f}s | {r['caption'][:70]} |" for r in part]
            md.append("")
    comp = [r for r in rows if not r["own"]]
    if comp:
        md += ["## 7. Đối thủ: giờ đăng & độ dài của reel thắng (x ≥ 3)", "",
               table([r for r in comp if r["x"] >= 3], lambda r: bucket_hour(r["gio"]), "Giờ đăng"), "",
               table([r for r in comp if r["x"] >= 3], lambda r: bucket_len(r["duration"]), "Độ dài"), ""]
        for k in sorted({r["kenh"] for r in comp}):
            g = sorted([r for r in comp if r["kenh"] == k], key=lambda r: -r["views"])[:8]
            md += [f"**{k} – 8 reel cao nhất**", "", "| Đăng lúc | View | Độ dài | Caption |", "|---|---|---|---|"]
            md += [f"| {r['dang_luc']} | {r['views']:,} | {(r['duration'] or 0):.0f}s | {r['caption'][:90]} |" for r in g]
            md.append("")
    md += bs_section(dir_)
    out_md = ROOT / "bao-cao" / f"so-lieu-{stamp}.md"
    out_md.write_text("\n".join(md), encoding="utf-8")
    print(f"Đã ghi {out_csv}\nĐã ghi {out_md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
