"""Thu thập số liệu Facebook – CHỈ XEM, không bấm/đăng/sửa gì (Agent Quản lý Kênh, 14/12/2026).

Dùng trình duyệt Cốc Cốc tự động của Studio Video (cổng CDP 9333, đã đăng nhập Business Suite):
mở CỬA SỔ RIÊNG chạy ngầm (Target.createTarget, như dang_facebook.Composer) -> mở trang -> chụp ảnh + chép chữ
-> đóng đúng các trang mình mở. KHÔNG đụng tab Google Flow.

An toàn: chỉ chạy khi app Studio Video RẢNH (không tạo video, không có việc chờ, không sắp đăng bài) – kiểm lại
trước MỖI trang; bận giữa chừng thì dừng ngay, đóng trang của mình.

  py -I -X utf8 tools/thu_thap_fb.py trang-thai
  py -I -X utf8 tools/thu_thap_fb.py cho-ranh [--toi-da 10800]
  py -I -X utf8 tools/thu_thap_fb.py chup <url> <ten> [--cuon 6]
  py -I -X utf8 tools/thu_thap_fb.py thu-thap [--cho-ranh] [--toi-da 10800]
"""
from __future__ import annotations

import argparse
import ctypes
import json
import socket
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDIO = Path(r"D:\Làm video AI\Làm video AI")
OUT_ROOT = ROOT / "du-lieu" / "tu-dong"
PORT = 9333
APP = "http://127.0.0.1:8765"
LIVE = {"waiting", "writing", "queued", "generating", "merging", "approved"}

PAGES = [  # 3 kênh anh giao 14/12/2026
    {"ten": "heo-khoe", "name": "Heo Khỏe Mỗi Ngày", "asset_id": "1461480957047397", "pid": "61596869620945"},
    {"ten": "nai-khoe", "name": "Thu Thảo - Nái Khỏe Con Đông", "asset_id": "1391578214050187", "pid": "61596858132870"},
    {"ten": "co-lai", "name": "Nuôi Heo Có Lãi", "asset_id": "1393563480517087", "pid": "61596755686010"},
    # 3 page người nói (anh chốt 15/12: em quản lý cả 6 page). Chưa biết profile.php?id nên chưa lấy tab Reels,
    # chỉ lấy Business Suite theo asset_id. Biết id thì điền "pid".
    {"ten": "bi-kip", "name": "Thu Thảo - Bí Kíp Chuồng Heo", "asset_id": "1498215826713805", "pid": ""},
    {"ten": "meo-nho", "name": "Thu Thảo - Mẹo Nhỏ Lợi Lớn", "asset_id": "1485708091298319", "pid": ""},
    {"ten": "meo-365", "name": "Thu Thảo - 365 Mẹo Chăn Nuôi", "asset_id": "1476843658849767", "pid": ""},
]
BS = "https://business.facebook.com/latest"
VIEWS = [  # (hậu tố tên file, đường dẫn) – Business Suite theo asset_id
    ("tong-quan", BS + "/insights/results?asset_id={aid}"),
    ("noi-dung", BS + "/insights/content?asset_id={aid}"),
    ("nguoi-xem", BS + "/insights/people?asset_id={aid}"),  # /insights/audience tự chuyển về Trang chủ
    ("so-sanh", BS + "/insights/benchmark?asset_id={aid}"),
    ("tong-quat", BS + "/insights/overview?asset_id={aid}"),
    ("bai-dang", BS + "/content_management?asset_id={aid}"),
]
TABS_DOI_TUONG = [("xu-huong", "Xu hướng"), ("tiem-nang", "Đối tượng tiềm năng")]  # dùng với lệnh bu


# ------------------------------------------------------------------ app có rảnh không
def _get(path: str):
    with urllib.request.urlopen(APP + path, timeout=8) as r:
        return json.loads(r.read().decode("utf-8"))


def port_open(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex(("127.0.0.1", port)) == 0


def ly_do_ban() -> list[str]:
    """Danh sách lý do app đang bận (rỗng = rảnh). App không mở thì coi là rảnh về phía app."""
    why = []
    if port_open(8765):
        try:
            jobs = _get("/api/jobs")
            q = jobs.get("queue") or {}
            if q.get("running"):
                why.append("hàng chờ đang chạy")
            if q.get("waiting"):
                why.append(f"{q['waiting']} video chờ lượt")
            for j in jobs.get("jobs", []):
                if j.get("status") in LIVE:
                    why.append(f"việc {j.get('id')} đang '{j.get('status')}'")
        except Exception as e:  # noqa: BLE001
            why.append(f"không đọc được /api/jobs ({e})")
        try:
            act = _get("/api/activity")
            if act.get("busy"):
                why.append("app báo busy")
            for r in act.get("running", []) or []:
                why.append(f"đang chạy: {str(r.get('label') or r.get('kind') or r)[:60]}")
        except Exception:  # noqa: BLE001
            pass
    now = time.time()
    for f in (STUDIO / "ket-qua").glob("*/_facebook.json"):  # sắp/đang đăng bài -> nhường
        try:
            if now - f.stat().st_mtime > 3 * 86400:
                continue
            s = json.loads(f.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        st = s.get("status")
        if st in ("pending", "posting"):
            why.append(f"đang đăng {f.parent.name[-30:]}")
        at = s.get("at") or s.get("fb_at")
        if st == "scheduled" and isinstance(at, (int, float)) and -600 < at - now < 1800:
            why.append(f"sắp đăng theo lịch {f.parent.name[-30:]}")
    return why


def cho_ranh(toi_da: int, lien_tiep: int = 3, nghi: int = 60) -> bool:
    """Chờ app rảnh `lien_tiep` lần kiểm liên tiếp (cách nhau `nghi` giây)."""
    t0, ok = time.time(), 0
    while time.time() - t0 < toi_da:
        why = ly_do_ban()
        ok = ok + 1 if not why else 0
        stamp = datetime.now().strftime("%H:%M")
        print(f"[{stamp}] {'rảnh' if not why else 'bận: ' + '; '.join(why[:3])}", flush=True)
        if ok >= lien_tiep:
            return True
        time.sleep(nghi)
    return False


# ------------------------------------------------------------------ trình duyệt (chỉ xem)
def dong_cua_so_theo_tieu_de(prefix: str, cho: float = 8.0) -> int:
    """Đóng (WM_CLOSE) các cửa sổ Windows có tiêu đề bắt đầu bằng `prefix` – dùng mốc tiêu đề ngẫu nhiên nên
    không thể trúng cửa sổ khác. Trả về số cửa sổ đã đóng."""
    user32 = ctypes.windll.user32
    proc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    t0 = time.time()
    while time.time() - t0 < cho:
        found = []

        def cb(hwnd, _):
            n = user32.GetWindowTextLengthW(hwnd)
            if n:
                buf = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, buf, n + 1)
                if buf.value.startswith(prefix):
                    found.append(hwnd)
            return True

        user32.EnumWindows(proc(cb), 0)
        if found:
            for h in found:
                user32.PostMessageW(ctypes.c_void_p(h), 0x0010, 0, 0)  # WM_CLOSE
            return len(found)
        time.sleep(0.5)
    return 0


class CuaSoRieng:
    """MỘT cửa sổ riêng chạy ngầm cho cả lượt thu thập (mở trang lần lượt trong cùng 1 tab), xong thì đóng hẳn.

    14/12/2026 – Cốc Cốc: đóng tab cuối của 1 cửa sổ thì cửa sổ KHÔNG đóng mà tự bật "Thẻ mới" -> bản cũ (mỗi
    trang 1 cửa sổ, lấy 'trang mới đầu tiên') vừa để sót cửa sổ, vừa có lúc vớ nhầm "Thẻ mới". Nay: nhận đúng
    tab theo targetId; đóng cửa sổ bằng mốc tiêu đề ngẫu nhiên + WM_CLOSE."""

    def __enter__(self):
        if not port_open(PORT):
            raise RuntimeError("Cốc Cốc tự động chưa mở (cổng 9333). Không tự mở để khỏi đụng Studio Video.")
        from playwright.sync_api import sync_playwright
        self.prev = ctypes.windll.user32.GetForegroundWindow()
        self.pw = sync_playwright().start()
        self.browser = self.pw.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}", timeout=120000)
        self.cdp = self.browser.new_browser_cdp_session()
        self.tab, self.tid = None, None
        return self

    def _all_pages(self):
        return [p for c in self.browser.contexts for p in c.pages]

    def _targets(self) -> dict:
        return {t["targetId"]: t for t in self.cdp.send("Target.getTargets")["targetInfos"] if t["type"] == "page"}

    @staticmethod
    def _tid_of(pg) -> str | None:
        s = pg.context.new_cdp_session(pg)
        try:
            return s.send("Target.getTargetInfo")["targetInfo"]["targetId"]
        finally:
            try:
                s.detach()
            except Exception:  # noqa: BLE001
                pass

    def _con_tab(self) -> bool:
        return bool(self.tab) and not self.tab.is_closed() and self.tid in self._targets()

    def mo(self, url: str):
        """Mở url trong tab riêng của em (lần đầu: tạo cửa sổ mới chạy ngầm; sau đó: chuyển trang trong tab đó)."""
        if self._con_tab():
            try:
                self.tab.goto(url, wait_until="domcontentloaded", timeout=90000)
            except Exception:  # noqa: BLE001  (Facebook hay treo 'load' – vẫn đọc được)
                pass
            return self.tab
        before = set(map(id, self._all_pages()))
        tid = self.cdp.send("Target.createTarget", {"url": url, "newWindow": True, "background": True})["targetId"]
        self.tid = tid
        pg = None
        for _ in range(90):
            time.sleep(1)
            if tid not in self._targets():  # lệnh CDP này còn để Playwright (sync) xử lý sự kiện "có trang mới"
                continue
            for p in self._all_pages():  # chỉ dò trang mới xuất hiện -> không gắn vào tab Flow / tab đăng bài
                if id(p) in before:
                    continue
                try:
                    if self._tid_of(p) == tid:
                        pg = p
                        break
                except Exception:  # noqa: BLE001
                    pass
            if pg:
                break
        if self.prev:
            ctypes.windll.user32.SetForegroundWindow(self.prev)  # trả lại cửa sổ anh đang dùng
        if pg is None:
            self.dong_cua_so()
            raise RuntimeError("Không mở được cửa sổ mới (90 giây)")
        self.tab = pg
        pg.on("dialog", lambda d: d.dismiss())
        return pg

    def xong(self, pg) -> None:
        """Xong 1 trang: giữ tab để mở trang sau (khỏi sinh thêm cửa sổ)."""

    def dong_cua_so(self) -> None:
        """Đóng hẳn cửa sổ của em. Nếu app vừa chuyển sang ĐĂNG BÀI mà tab em đang ở Business Suite thì để nguyên
        (Studio có thể đang dùng lại đúng tab đó – dang_facebook lấy mọi trang business.facebook.com)."""
        if not self.tid:
            return
        try:
            alive = self._con_tab()
        except Exception:  # noqa: BLE001
            alive = False
        if not alive:  # chưa bắt được Page (hoặc Page đã đóng) -> đóng theo targetId nếu còn
            try:
                if self.tid in self._targets():
                    self.cdp.send("Target.closeTarget", {"targetId": self.tid})
            except Exception:  # noqa: BLE001
                pass
            self.tab, self.tid = None, None
            return
        if "business.facebook.com" in (self.tab.url or "") and ly_do_ban():
            print("  (để nguyên tab Business Suite cho Studio – app vừa bận)", flush=True)
            self.tab, self.tid = None, None
            return
        moc = f"tt-agent-dong-{int(time.time() * 1000) % 10**9}"
        closed = 0
        try:
            self.tab.goto("about:blank", timeout=15000)
            self.tab.evaluate("t => { document.title = t; }", moc)
            closed = dong_cua_so_theo_tieu_de(moc)
        except Exception:  # noqa: BLE001
            pass
        if not closed:  # dự phòng: đóng tab (cửa sổ có thể còn lại 1 "Thẻ mới")
            try:
                self.cdp.send("Target.closeTarget", {"targetId": self.tid})
            except Exception:  # noqa: BLE001
                pass
        self.tab, self.tid = None, None

    def __exit__(self, *exc):
        self.dong_cua_so()
        try:
            self.pw.stop()
        except Exception:  # noqa: BLE001
            pass


JS_TEXT = """() => {
  // chữ của trang + của vùng cuộn lớn nhất (Business Suite cuộn trong khung riêng)
  const els = [...document.querySelectorAll('div,main,section')].filter(e => e.scrollHeight > e.clientHeight + 50
      && getComputedStyle(e).overflowY.match(/auto|scroll/));
  els.sort((a,b) => b.clientHeight*b.clientWidth - a.clientHeight*a.clientWidth);
  const links = [...document.querySelectorAll('a[href]')].map(a => ({t: (a.innerText || a.getAttribute('aria-label') || '').trim().slice(0, 60), h: a.href}))
      .filter(x => /insights|audience|content_management|professional_dashboard|page_status/.test(x.h));
  return {title: document.title, url: location.href, text: document.body.innerText,
          scrollers: els.length, links};
}"""
JS_SCROLL = """(i) => {
  const els = [...document.querySelectorAll('div,main,section')].filter(e => e.scrollHeight > e.clientHeight + 50
      && getComputedStyle(e).overflowY.match(/auto|scroll/));
  els.sort((a,b) => b.clientHeight*b.clientWidth - a.clientHeight*a.clientWidth);
  const el = els[0] || document.scrollingElement;
  el.scrollTop = el.scrollTop + el.clientHeight * 0.85;
  window.scrollBy(0, window.innerHeight * 0.85);
  return el.scrollTop;
}"""


def chup_trang(win: CuaSoRieng, url: str, ten: str, out: Path, cuon: int = 6, bam: str | None = None) -> dict:
    why = ly_do_ban()
    if why:
        raise RuntimeError("App bận – dừng: " + "; ".join(why[:3]))
    pg = win.mo(url)
    try:
        pg.wait_for_load_state("domcontentloaded", timeout=90000)
    except Exception:  # noqa: BLE001
        pass
    try:  # khung nhìn cao hơn -> bảng ảo hiện nhiều hàng hơn (chỉ tab của em)
        pg.set_viewport_size({"width": 1500, "height": 2400})
    except Exception:  # noqa: BLE001
        pass
    pg.wait_for_timeout(9000)
    if bam:  # tab không có link riêng (vd. "Đối tượng tiềm năng") – chỉ bấm tab để XEM, không đổi gì
        try:
            pg.get_by_text(bam, exact=True).first.click(timeout=15000)
            pg.wait_for_timeout(6000)
        except Exception as e:  # noqa: BLE001
            print(f"  ! không bấm được tab '{bam}': {e}", flush=True)
    texts = []
    info = pg.evaluate(JS_TEXT)
    texts.append(info["text"])
    chup_anh(pg, out / f"{ten}.png")
    for i in range(cuon):  # cuộn để bảng ảo (virtualized) hiện thêm hàng
        dung_neu_ban(win, pg)
        pg.evaluate(JS_SCROLL, i)
        try:  # bảng Nội dung cuộn trong khung riêng: lăn chuột ảo (CDP) ngay trên bảng
            vs = pg.viewport_size or {"width": 1300, "height": 800}
            pg.mouse.move(vs["width"] * 0.6, vs["height"] * 0.6)
            pg.mouse.wheel(0, vs["height"] * 0.7)
        except Exception:  # noqa: BLE001
            pass
        pg.wait_for_timeout(1800)
        t = pg.evaluate(JS_TEXT)["text"]
        if t not in texts:
            texts.append(t)
        if i in (1, 3):
            chup_anh(pg, out / f"{ten}-cuon{i + 1}.png")
    (out / f"{ten}.txt").write_text("\n\n===== CUỘN =====\n\n".join(texts), encoding="utf-8", errors="replace")
    if info.get("links"):  # chữ cắt ngang emoji để lại nửa cặp surrogate → errors="replace"
        (out / f"{ten}.links.json").write_text(json.dumps(info["links"], ensure_ascii=False, indent=1),
                                               encoding="utf-8", errors="replace")
    rec = {"ten": ten, "url_mo": url, "url_that": pg.url, "title": info["title"],
           "luc": datetime.now().isoformat(timespec="seconds")}
    win.xong(pg)
    return rec


def chup_anh(pg, path: Path) -> bool:
    """Chụp ảnh nhưng KHÔNG để lỗi chụp làm mất số liệu (cửa sổ chạy ngầm đôi khi không vẽ -> treo)."""
    try:
        pg.screenshot(path=str(path), timeout=20000, animations="disabled")
        return True
    except Exception as e:  # noqa: BLE001
        print(f"    (bỏ ảnh {path.name}: {str(e).splitlines()[0][:80]})", flush=True)
        return False


def dung_neu_ban(win: CuaSoRieng, pg) -> None:
    """Anh bấm 'Duyệt và đăng' / app nhận việc giữa chừng -> thôi đụng vào trình duyệt NGAY, nhường Studio."""
    why = ly_do_ban()
    if why:
        win.dong_cua_so()
        raise RuntimeError("App bận giữa chừng – dừng: " + "; ".join(why[:3]))


DOI_THU = [  # anh gửi 14/12/2026
    {"ten": "dt-nuoi-lon-kheo", "name": "Nuôi Lợn Khéo", "url": "https://www.facebook.com/profile.php?id=61594363556480&sk=reels_tab"},
    {"ten": "dt-dai-hiep-lon-rung", "name": "Đại Hiệp Lợn Rừng", "url": "https://www.facebook.com/profile.php?id=61594474359835&sk=reels_tab"},
    {"ten": "dt-chan-nuoi-cung-nha-nong", "name": "Chăn Nuôi Cùng Nhà Nông", "url": "https://www.facebook.com/channuoicungnhanong.1/reels/"},
]
JS_REELS = """() => {
  const seen = new Set(), out = [];
  for (const a of document.querySelectorAll('a[href*="/reel/"]')) {
    const h = a.href.split('?')[0]; if (seen.has(h)) continue; seen.add(h);
    out.push({url: h, views_text: (a.innerText || '').trim().split('\\n')[0]});
  }
  return {title: document.title, items: out};
}"""


def parse_views(t: str) -> int:
    import re
    t = (t or "").strip().lower().replace(",", ".")
    m = re.match(r"([\d.]+)\s*(triệu|tr|m|k|n|nghìn|ngàn)?", t)
    if not m:
        return 0
    try:
        n = float(m.group(1)) if m.group(2) else float(m.group(1).replace(".", ""))
    except ValueError:
        return 0
    return int(n * {"triệu": 1e6, "tr": 1e6, "m": 1e6, "k": 1e3, "n": 1e3, "nghìn": 1e3, "ngàn": 1e3}.get(m.group(2) or "", 1))


def lay_reels(win: CuaSoRieng, url: str, ten: str, out: Path, scrolls: int = 40) -> dict:
    """Danh sách reel + lượt xem hiển thị trên tab Reels (chỉ xem, cuộn bằng JS)."""
    import re
    why = ly_do_ban()
    if why:
        raise RuntimeError("App bận – dừng: " + "; ".join(why[:3]))
    pg = win.mo(url)
    pg.wait_for_timeout(7000)
    key = url.split("id=")[-1].split("&")[0] if "id=" in url else url.split("facebook.com/")[-1].split("/")[0]
    if key not in pg.url:  # chốt: đúng trang mình mở mới đọc
        raise RuntimeError(f"Trang mở ra không khớp ({pg.url[:80]})")
    last, still = 0, 0
    for k in range(scrolls):
        if k % 3 == 0:
            dung_neu_ban(win, pg)
        pg.evaluate("() => window.scrollBy(0, 3000)")
        pg.wait_for_timeout(1800)
        n = pg.evaluate("() => new Set([...document.querySelectorAll('a[href*=\"/reel/\"]')].map(a => a.href.split('?')[0])).size")
        still = still + 1 if n == last else 0
        last = n
        if still >= 3:
            break
    data = pg.evaluate(JS_REELS)
    ok =re.compile(r"[\d.,]+\s*(K|N|M|B|Tr|tr|triệu|nghìn|ngàn|tỷ)?(\s*(lượt xem|view))?")
    reels = [{**r, "id": r["url"].rstrip("/").split("/")[-1], "views": parse_views(r["views_text"])}
             for r in data["items"] if ok.fullmatch((r["views_text"] or "").strip())]
    rec = {"ten": ten, "url": url, "url_that": pg.url, "title": data["title"],
           "luc": datetime.now().isoformat(timespec="seconds"), "so_reel": len(reels), "reels": reels}
    (out / f"{ten}-reels.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    chup_anh(pg, out / f"{ten}.png")  # sau khi đã ghi số liệu
    win.xong(pg)
    return rec


def meta_reels(f: Path, toi_da: int = 80) -> None:
    """Bổ sung giờ đăng/độ dài/tiêu đề cho từng reel bằng yt-dlp --skip-download (KHÔNG dùng trình duyệt)."""
    import subprocess
    rec = json.loads(f.read_text(encoding="utf-8-sig"))
    for r in rec["reels"][:toi_da]:
        if r.get("timestamp"):
            continue
        try:
            p = subprocess.run([sys.executable, "-I", "-m", "yt_dlp", "--skip-download", "-j", "--no-warnings", r["url"]],
                               capture_output=True, text=True, encoding="utf-8", timeout=60)
            j = json.loads(p.stdout.strip().splitlines()[-1]) if p.stdout.strip() else {}
        except Exception:  # noqa: BLE001
            j = {}
        for k in ("timestamp", "duration", "title", "description", "view_count", "like_count", "comment_count"):
            if j.get(k) is not None:
                r[k] = j[k]
        f.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"  ✓ meta {f.name}: {sum(1 for r in rec['reels'] if r.get('timestamp'))}/{len(rec['reels'])} reel có giờ đăng")


def thu_thap(out: Path, cuon: int, reels: bool = True, views: list | None = None) -> list[dict]:
    recs = []
    with CuaSoRieng() as win:
        if reels:
            nguon = [{"ten": p["ten"], "name": p["name"],
                      "url": f"https://www.facebook.com/profile.php?id={p['pid']}&sk=reels_tab"} for p in PAGES
                     if p.get("pid")] + DOI_THU
            for p in nguon:
                try:
                    r = lay_reels(win, p["url"], p["ten"], out)
                    print(f"  ✓ reels {p['ten']}: {r['so_reel']} reel", flush=True)
                    recs.append({"ten": p["ten"] + "-reels", "page": p["name"], "so_reel": r["so_reel"]})
                except Exception as e:  # noqa: BLE001
                    print(f"  ✗ reels {p['ten']}: {e}", flush=True)
                    recs.append({"ten": p["ten"] + "-reels", "loi": str(e)[:300]})
                    if "App bận" in str(e):
                        return recs
                (out / "index.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")
        for p in PAGES:
            for suf, tpl in (views or VIEWS):
                ten = f"{p['ten']}-{suf}"
                try:
                    r = chup_trang(win, tpl.format(aid=p["asset_id"]), ten, out, cuon)
                    r["page"] = p["name"]
                    print(f"  ✓ {ten}: {r['title'][:60]}", flush=True)
                except Exception as e:  # noqa: BLE001
                    r = {"ten": ten, "loi": str(e)[:300], "page": p["name"]}
                    print(f"  ✗ {ten}: {e}", flush=True)
                    if "App bận" in str(e):
                        recs.append(r)
                        return recs
                recs.append(r)
                (out / "index.json").write_text(json.dumps(recs, ensure_ascii=False, indent=1), encoding="utf-8")
    return recs


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("trang-thai")
    c = sub.add_parser("cho-ranh")
    c.add_argument("--toi-da", type=int, default=10800)
    s = sub.add_parser("chup")
    s.add_argument("url")
    s.add_argument("ten")
    s.add_argument("--cuon", type=int, default=6)
    m = sub.add_parser("meta")
    m.add_argument("thu_muc")
    t = sub.add_parser("thu-thap")
    t.add_argument("--cho-ranh", action="store_true")
    t.add_argument("--toi-da", type=int, default=10800)
    t.add_argument("--cuon", type=int, default=6)
    t.add_argument("--nhe", action="store_true",
                   help="bản gọn mỗi sáng (anh 15/12): chỉ Tổng quan + Nội dung của 6 page, không reels/đối thủ")
    b = sub.add_parser("bu", help="chụp bù vài mục vào thư mục lượt cũ")
    b.add_argument("--vao", required=True, help="thư mục lượt cũ trong du-lieu/tu-dong")
    b.add_argument("--muc", required=True, help="tên mục, phẩy cách: dt-dai-hiep-lon-rung,heo-khoe-tong-quan,…")
    b.add_argument("--cuon", type=int, default=6)
    a = ap.parse_args()

    if a.cmd == "bu":
        out = Path(a.vao)
        muc = [m.strip() for m in a.muc.split(",") if m.strip()]
        reels = {p["ten"]: f"https://www.facebook.com/profile.php?id={p['pid']}&sk=reels_tab" for p in PAGES if p.get("pid")}
        reels.update({d["ten"]: d["url"] for d in DOI_THU})
        views = {f"{p['ten']}-{suf}": (tpl.format(aid=p["asset_id"]), None) for p in PAGES for suf, tpl in VIEWS}
        for p in PAGES:  # tab trong trang Đối tượng: bấm tên tab rồi mới chép
            for suf, tab in TABS_DOI_TUONG:
                views[f"{p['ten']}-{suf}"] = (BS + f"/insights/people?asset_id={p['asset_id']}", tab)
        idx_f = out / "index.json"
        idx = json.loads(idx_f.read_text(encoding="utf-8")) if idx_f.exists() else []
        if ly_do_ban():
            print("App bận – chưa chụp bù.")
            return 2
        with CuaSoRieng() as win:
            for m in muc:
                try:
                    if m in reels:
                        r = lay_reels(win, reels[m], m, out)
                        rec = {"ten": m + "-reels", "so_reel": r["so_reel"], "bu": True}
                    elif m in views:
                        r = chup_trang(win, views[m][0], m, out, a.cuon, views[m][1])
                        rec = {**r, "bu": True}
                    else:
                        print("  ? không biết mục", m)
                        continue
                    print(f"  ✓ {m}", flush=True)
                except Exception as e:  # noqa: BLE001
                    rec = {"ten": m, "loi": str(e)[:300], "bu": True}
                    print(f"  ✗ {m}: {e}", flush=True)
                idx = [x for x in idx if x.get("ten") not in (rec["ten"], m, m + "-reels")] + [rec]
                idx_f.write_text(json.dumps(idx, ensure_ascii=False, indent=1), encoding="utf-8")
                if "App bận" in str(rec.get("loi", "")):
                    break
        for m in muc:
            f = out / f"{m}-reels.json"
            if m in reels and f.exists():
                meta_reels(f)
        return 0

    if a.cmd == "trang-thai":
        why = ly_do_ban()
        print("App Studio Video:", "RẢNH" if not why else "BẬN – " + "; ".join(why))
        print("Cốc Cốc tự động (9333):", "đang mở" if port_open(PORT) else "chưa mở")
        return 0
    if a.cmd == "cho-ranh":
        return 0 if cho_ranh(a.toi_da) else 2
    if a.cmd == "meta":
        for f in sorted(Path(a.thu_muc).glob("*-reels.json")):
            meta_reels(f)
        return 0

    out = OUT_ROOT / (datetime.now().strftime("%Y%m%d_%H%M") + ("_nhe" if getattr(a, "nhe", False) else ""))
    out.mkdir(parents=True, exist_ok=True)
    if a.cmd == "chup":
        with CuaSoRieng() as win:
            print(json.dumps(chup_trang(win, a.url, a.ten, out, a.cuon), ensure_ascii=False, indent=1))
        print("Lưu ở:", out)
        return 0
    if a.cmd == "thu-thap":
        if a.cho_ranh and not cho_ranh(a.toi_da):
            print("Hết thời gian chờ – app vẫn bận, chưa thu thập.")
            return 2
        if ly_do_ban():
            print("App bận – chưa thu thập:", "; ".join(ly_do_ban()))
            return 2
        recs = thu_thap(out, a.cuon, reels=not a.nhe, views=[v for v in VIEWS if v[0] in ("tong-quan", "noi-dung")] if a.nhe else None)
        for f in sorted(out.glob("*-reels.json")):     # sau khi đã đóng trình duyệt: yt-dlp, không đụng Cốc Cốc
            meta_reels(f)
        loi = [r for r in recs if r.get("loi")]
        print(f"Xong: {len(recs) - len(loi)}/{len(recs)} trang. Lưu ở: {out}")
        return 0 if not loi else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
