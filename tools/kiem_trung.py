"""Kiểm trùng chủ đề trên CẢ HỆ trước khi ra lệnh sản xuất (15/12/2026).

Luật (CLAUDE.md, việc 4 + CHIEN-LUOC-TU-DONG.md mục 4): không cùng chủ đề trên cả hệ trong 7 ngày;
hai page không đăng cùng chủ đề trong cùng một buổi.

Nguồn (CHỈ ĐỌC, bên Studio): yeu-cau/*.json (ý tưởng, page, giờ tạo) + ket-qua/*/_facebook.json (giờ đăng / hẹn giờ).
Tính cả bài chưa đăng (đã tạo trong 7 ngày) và bài hẹn giờ sắp lên.

  kiem_trung.py "Bã đậu để qua đêm bị chua"            # ứng viên -> danh sách bài giống, mã thoát 1 nếu TRÙNG
  kiem_trung.py "..." --ngay 10
  kiem_trung.py --tu-kiem                                # tìm cặp trùng có sẵn trong 7 ngày qua (báo cáo)
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
import unicodedata
from itertools import combinations
from pathlib import Path

STUDIO = Path(r"D:\Làm video AI\Làm video AI")
STOP = set("""y tuong heo lon nai con cho cua va la thi ma mot hai ba bon nam khi truoc sau nho viec lam cach meo de an
bi khong co nhieu ngay moi the nay nhu nha minh ca em anh chi ra vao di len xuong voi tu den rat qua hay biet duoc can
phai dung cung chi toan bo dang vua van dau gi sao nao vi tai neu thoi luc lan ngay kho khan giai phap ket qua mua
hon hoi nhanh lau sach ngon""".split())


def bo_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


# từ chức năng (có dấu) – không bao giờ tính
STOP_ACC = set("""ý tưởng heo lợn con cho của và là thì mà một hai ba bốn năm khi trước sau nhỏ việc làm cách mẹo để
bị không có nhiều ngày mới thế này như nhà mình cả em anh chị ra vào đi lên xuống với từ đến rất quá hay biết được cần
phải dùng cũng chỉ toàn bộ đang vừa vẫn đâu gì sao nào vì tại nếu thôi lúc lần khó khăn giải pháp kết quả mua hơn hỏi
nhanh lâu sạch ngon trong ngoài thêm bỏ đổ hết luôn ngay mỗi các những đã sẽ rồi nữa lại bà con nuôi chăn tình trạng
video cảnh ảnh bìa kênh đăng làm lại thử""".split())
# từ chung của ngành – chỉ tính khi đứng thành cụm với từ riêng ("cám viên", "máng inox")
CHUNG = set("""cám máng ăn chuồng nái thịt nước rau ngô sắn bột uống ngủ nằm đàn ô ổ trộn rét đêm ngày mùa mưa lạnh nóng
ấm tết bán độ chỉnh mẹ bằng chỗ nền sát đợt thân dây bao cân kg tuổi tháng tuần sáng tối trưa chiều trời đông hè xuất
tăng giảm khoẻ khỏe yếu nhiều ít lớn bé to cao thấp tốt xấu mất tiền đồng nghìn trăm""".split())
CUM_CHUNG = {"cai sữa", "nuôi con", "mới đẻ", "sau sinh", "lợn con", "heo con", "lợn thịt", "heo thịt", "lợn nái", "heo nái",
             "bán tết", "rét đậm", "mùa đông", "ngày rét", "đêm rét", "tiền cám", "giá cám", "xuất chuồng"}


def _tach(s: str) -> list[str]:
    return [t for t in re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", (s or "").lower())) if len(t) > 1 or t == "ổ"]


def tu_khoa(s: str) -> tuple[set[str], set[str]]:
    """(từ riêng, cụm 2 từ) – so bằng chữ CÓ DẤU (bỏ dấu thì 'bã đậu' lẫn với 'ba', 'đầu')."""
    w = _tach(s)
    rieng = {t for t in w if t not in STOP_ACC and t not in CHUNG}
    cum = {f"{a} {b}" for a, b in zip(w, w[1:])
           if a not in STOP_ACC and b not in STOP_ACC and not (a in CHUNG and b in CHUNG)} - CUM_CHUNG
    return rieng, cum


def tu_khoa_slug(slug: str) -> tuple[set[str], set[str]]:
    """Bài cũ chỉ có tên thư mục không dấu: so bằng chữ bỏ dấu."""
    w = [t for t in re.split(r"[^a-z0-9]+", slug.lower()) if t and not t.isdigit()]
    stop = {bo_dau(x) for x in STOP_ACC} - {"dau"}
    chung = {bo_dau(x) for x in CHUNG}
    rieng = {t for t in w if t not in stop and t not in chung and len(t) > 1}
    cum = {f"{a} {b}" for a, b in zip(w, w[1:]) if a not in stop and b not in stop and not (a in chung and b in chung)}
    return rieng, cum


def ten_page() -> dict:
    try:
        cfg = json.loads((STUDIO / "tools" / "config.json").read_text(encoding="utf-8"))
        return {p["asset_id"]: p["name"] for p in cfg["facebook"]["pages"]}
    except (OSError, KeyError, json.JSONDecodeError):
        return {}


def bai_gan_day(ngay: int) -> list[dict]:
    """Mọi bài đã tạo/đăng/hẹn trong `ngay` ngày qua (và hẹn giờ sắp tới)."""
    tu = time.time() - ngay * 86400
    names = ten_page()
    out, seen = [], set()
    for f in sorted((STUDIO / "yeu-cau").glob("*.json")):
        try:
            j = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        run = Path(j.get("run_dir") or "").name
        fb = {}
        if run and (STUDIO / "ket-qua" / run / "_facebook.json").exists():
            try:
                fb = json.loads((STUDIO / "ket-qua" / run / "_facebook.json").read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                fb = {}
        posted = fb.get("posted") or {}
        if posted:
            for aid, v in posted.items():
                t = v.get("fb_scheduled_for") or v.get("at") or j.get("created") or 0
                out.append({"run": run, "page": v.get("page") or names.get(aid, aid), "t": float(t),
                            "trang_thai": "đã đăng/hẹn", "chu_de": (j.get("idea") or "").splitlines()[0][:140]})
        else:
            if j.get("status") in ("error", "cancelled", "canceled", "deleted"):
                seen.add(run)
                continue  # việc lỗi/huỷ: không thành bài, không tính trùng
            t = float(j.get("created") or 0)
            if not j.get("page") and time.time() - t > 2 * 86400:
                seen.add(run)
                continue  # việc không chọn page, quá 2 ngày chưa đăng: coi như bản nháp
            out.append({"run": run or f.stem, "page": names.get(str(j.get("page") or ""), "(chưa chọn page)"), "t": t,
                        "trang_thai": "chưa đăng" if j.get("status") == "done" else (j.get("status") or "?"),
                        "chu_de": (j.get("idea") or "").splitlines()[0][:140]})
        seen.add(run)
    for d in (STUDIO / "ket-qua").iterdir():  # bài cũ không có yeu-cau
        if not d.is_dir() or d.name in seen or not (d / "_facebook.json").exists():
            continue
        try:
            fb = json.loads((d / "_facebook.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        for aid, v in (fb.get("posted") or {}).items():
            t = v.get("fb_scheduled_for") or v.get("at") or 0
            out.append({"run": d.name, "page": v.get("page") or names.get(aid, aid), "t": float(t),
                        "trang_thai": "đã đăng/hẹn", "chu_de": re.sub(r"_\d{8}_\d{4}$", "", d.name)})
    for r in out:
        co_dau = bo_dau(r["chu_de"]) != r["chu_de"].lower()
        r["slug"] = not co_dau
        r["kw"], r["bg"] = tu_khoa(r["chu_de"]) if co_dau else tu_khoa_slug(r["chu_de"] + "-" + r["run"])
    return [r for r in out if r["t"] >= tu]


def dac_trung(text: str, r: dict) -> tuple[set, set]:
    """Từ khoá của ứng viên theo cùng kiểu với bài r (có dấu / bỏ dấu)."""
    return tu_khoa_slug(bo_dau(text).replace(" ", "-")) if r.get("slug") else tu_khoa(text)


def so_sanh(text: str, r: dict) -> tuple[int, list[str], bool]:
    kw, bg = dac_trung(text, r)
    chung_bg = sorted(bg & r["bg"])
    chung_kw = sorted(kw & r["kw"])
    diem = len(chung_kw) + 2 * len(chung_bg)
    jac = len(kw & r["kw"]) / max(1, len(kw | r["kw"]))
    # trùng khi: ≥ 2 cụm riêng chung · hoặc 1 cụm riêng + ≥ 2 từ riêng chung · hoặc giống nhau ≥ 40% từ riêng
    trung_ = len(chung_bg) >= 2 or (len(chung_bg) >= 1 and len(chung_kw) >= 2) or jac >= 0.4
    return diem, chung_bg + [k for k in chung_kw if not any(k in b.split() for b in chung_bg)], trung_


def gio(t: float) -> str:
    return time.strftime("%d/%m %H:%M", time.localtime(t))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("chu_de", nargs="?")
    ap.add_argument("--ngay", type=int, default=7)
    ap.add_argument("--tu-kiem", action="store_true")
    a = ap.parse_args()
    bai = bai_gan_day(a.ngay)
    if a.tu_kiem:
        cap = []
        for x, y in combinations(bai, 2):
            if x["slug"] != y["slug"]:
                continue  # khác kiểu chữ – bỏ qua khi tự kiểm
            if x["run"] == y["run"]:
                continue
            bg = x["bg"] & y["bg"]
            kw = x["kw"] & y["kw"]
            jac = len(kw) / max(1, len(x["kw"] | y["kw"]))
            if len(bg) >= 2 or (bg and len(kw) >= 2) or jac >= 0.4:
                cap.append((len(kw) + 2 * len(bg), x, y, sorted(bg) or sorted(kw)))
        cap.sort(key=lambda c: -c[0])
        print(f"{len(bai)} bài trong {a.ngay} ngày · {len(cap)} cặp trùng chủ đề")
        for d, x, y, k in cap[:40]:
            cung_buoi = abs(x["t"] - y["t"]) < 4 * 3600 and x["page"] != y["page"]
            print(f"[{d}] {', '.join(k)}{'  ⚠ CÙNG BUỔI' if cung_buoi else ''}\n"
                  f"     {gio(x['t'])} {x['page']}: {x['chu_de'][:80]}\n"
                  f"     {gio(y['t'])} {y['page']}: {y['chu_de'][:80]}")
        return 0
    if not a.chu_de:
        print(__doc__)
        return 2
    kw, bg = tu_khoa(a.chu_de)
    kq = []
    for r in bai:
        d, chung, t = so_sanh(a.chu_de, r)
        if d:
            kq.append((d, chung, r, t))
    kq.sort(key=lambda k: (-k[3], -k[0]))
    co_trung = any(k[3] for k in kq)
    print(("TRÙNG" if co_trung else "KHÔNG TRÙNG") + f" · ứng viên: {a.chu_de} · từ riêng: {', '.join(sorted(kw))}"
          f" · cụm: {', '.join(sorted(bg))}")
    for d, chung, r, t in kq[:12]:
        print(f"  {'⚠' if t else ' '} [{d}] {gio(r['t'])} {r['page']} ({r['trang_thai']}): {r['chu_de'][:90]}"
              f"  ← chung: {', '.join(chung)}")
    return 1 if co_trung else 0


if __name__ == "__main__":
    sys.exit(main())
