"""Đổi ảnh bìa (thumbnail) cho Reel ĐÃ ĐĂNG / ĐÃ HẸN trên Facebook – Agent Quản lý Kênh, 16/12/2026.

Anh giao 16/12 ~16:50: "em tự đổi lại thumbnail lỗi mà các video đã đăng khi rảnh".
- Chỉ chạy khi app Studio RẢNH (thu_thap_fb.ly_do_ban rỗng 3 lần liên tiếp); bận giữa chừng thì dừng, đóng cửa sổ.
- Dùng 1 cửa sổ riêng chạy ngầm trong Cốc Cốc tự động (cổng 9333), xong đóng hẳn (thu_thap_fb.CuaSoRieng).
- Hàng chờ: lenh/doi-bia.json. Không xoá bài, không đăng lại, không sửa chữ bài.

  py -I -X utf8 tools/doi_bia_fb.py hang-cho
  py -I -X utf8 tools/doi_bia_fb.py do-tham [--cho-ranh] [--toi-da 21600]   # CHỈ XEM: chụp + chép chữ trang Nội dung
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thu_thap_fb as tf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
HANG = ROOT / "lenh" / "doi-bia.json"
OUT = ROOT / "du-lieu" / "tu-dong" / "doi-bia"
BS = "https://business.facebook.com/latest"


def doc_hang() -> list[dict]:
    try:
        return json.loads(HANG.read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        return []


def ghi_hang(ds: list[dict]) -> None:
    HANG.parent.mkdir(parents=True, exist_ok=True)
    HANG.write_text(json.dumps(ds, ensure_ascii=False, indent=1), encoding="utf-8")


def do_tham(out: Path) -> list[dict]:
    """CHỈ XEM: với mỗi page có bài chờ đổi bìa, mở trang Nội dung của Business Suite, chụp ảnh + chép chữ,
    rồi bấm thử các THẺ lọc (Reels / Đã lên lịch / Đã đăng) – chỉ là thẻ xem, không bấm nút sửa nào."""
    ds = [x for x in doc_hang() if x.get("trang_thai") == "cho"]
    aids = sorted({x["asset"] for x in ds})
    out.mkdir(parents=True, exist_ok=True)
    kq = []
    with tf.CuaSoRieng() as win:
        for aid in aids:
            for ten, url in (("noi-dung", f"{BS}/content_management?asset_id={aid}"),
                             ("reels", f"{BS}/content_management?asset_id={aid}&content_type=REELS")):
                why = tf.ly_do_ban()
                if why:
                    print("App bận – dừng:", "; ".join(why[:3]), flush=True)
                    return kq
                pg = win.mo(url)
                time.sleep(9)
                info = pg.evaluate(tf.JS_TEXT)
                tf.chup_anh(pg, out / f"{aid}-{ten}.png")
                (out / f"{aid}-{ten}.txt").write_text(info.get("text", ""), encoding="utf-8")
                # danh sách nút/thẻ nhìn thấy (để lập bước sửa bìa an toàn ở lượt sau)
                nut = pg.evaluate("""() => [...document.querySelectorAll('[role=tab],[role=button],a[role=link],[aria-label]')]
                    .map(e => ({r: e.getAttribute('role'), a: (e.getAttribute('aria-label') || '').slice(0, 80),
                                t: (e.innerText || '').trim().slice(0, 80)}))
                    .filter(x => x.a || x.t).slice(0, 400)""")
                (out / f"{aid}-{ten}-nut.json").write_text(json.dumps(nut, ensure_ascii=False, indent=1), encoding="utf-8")
                kq.append({"asset": aid, "trang": ten, "url": info.get("url"), "tieu_de": info.get("title")})
                print(f"  ✓ {aid} {ten}: {info.get('url')}", flush=True)
            for the in ("Đã lên lịch", "Đã đăng"):
                try:
                    pg.get_by_role("tab", name=the).first.click(timeout=5000)
                    time.sleep(6)
                    tf.chup_anh(pg, out / f"{aid}-the-{the.replace(' ', '-')}.png")
                    (out / f"{aid}-the-{the.replace(' ', '-')}.txt").write_text(pg.evaluate(tf.JS_TEXT).get("text", ""),
                                                                               encoding="utf-8")
                    print(f"  ✓ {aid} thẻ {the}", flush=True)
                except Exception as e:  # noqa: BLE001
                    print(f"  – {aid} không thấy thẻ '{the}' ({str(e)[:60]})", flush=True)
    return kq


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="lenh", required=True)
    sub.add_parser("hang-cho")
    p = sub.add_parser("do-tham")
    p.add_argument("--cho-ranh", action="store_true")
    p.add_argument("--toi-da", type=int, default=6 * 3600)
    a = ap.parse_args()
    if a.lenh == "hang-cho":
        for x in doc_hang():
            print(x.get("trang_thai"), x.get("gio"), x.get("page"), x.get("run", "")[-30:])
        return 0
    if a.cho_ranh and not tf.cho_ranh(a.toi_da):
        print("Hết giờ chờ – app vẫn bận.")
        return 2
    out = OUT / datetime.now().strftime("%Y%m%d_%H%M")
    kq = do_tham(out)
    print(json.dumps({"thu_muc": str(out), "trang": kq}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
