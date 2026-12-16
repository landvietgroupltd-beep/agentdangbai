"""App QUẢN LÝ FANPAGE (local) – anh 15/12/2026: "khi làm xong thì để trên app riêng, đã đóng gói thành app local,
là app quản lý fanpage để anh duyệt".

  * Xem các video em (Agent Quản lý Kênh) ra lệnh cho Studio: video thành phẩm, thumbnail, điểm chấm (nội dung là cốt lõi),
    lý do, caption em viết lại (anh sửa được), bình luận ghim đề xuất.
  * Anh bấm DUYỆT -> bộ điều phối (tools/dieu_phoi.py) thay caption + hẹn giờ đăng qua Studio; BỎ -> không đăng.
    App KHÔNG tự đăng: chỉ ghi quyết định vào lenh/quyet-dinh.json rồi gọi 1 lượt `dieu_phoi.py duyet`.
  * Lịch 18 khe (6 page × sáng/trưa/tối), nút DỪNG, công tắc "Tự đăng", báo cáo tuần.

Chạy: pythonw tools/mo_app_quan_ly.pyw (lối tắt "Quản lý Fanpage" trên Desktop) – máy chủ 127.0.0.1:8766.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dieu_phoi as dp  # noqa: E402

PORT = 8766
WEB = Path(__file__).resolve().parent / "app-quan-ly"
GHI = threading.Lock()
LAN_CUOI = [time.time()]

NHAN = {
    "cho-gui": "Chờ gửi Studio", "viet-kb": "Studio viết kịch bản – em sẽ chốt",
    "khong-dat-kb": "Bỏ – kịch bản không đạt (chưa tốn credit)",
    "dang-lam": "Studio đang tạo video", "cho-duyet": "Em đang chấm video",
    "cho-anh-duyet": "Chờ anh duyệt", "chon-1-trong-2": "Làm 2 lần vẫn lỗi – em chọn bản tốt hơn, chờ anh duyệt",
    "cho-anh": "Cờ đỏ – cần anh xem", "khong-dat": "Không đạt",
    "dat-cho-dang": "Đã duyệt – đang hẹn giờ", "da-hen": "Đã hẹn giờ trên Facebook", "cho-studio-dang": "Studio đang chờ đăng – chưa lên Facebook", "loi-dang": "Lỗi hẹn đăng",
    "loi": "Studio lỗi", "trung": "Bỏ – trùng chủ đề", "bo": "Bỏ", "anh-bo": "Anh đã bỏ", "thu": "Chạy thử",
}
DUOC_QUYET = dp.DUOC_QUYET


def _studio_job(job_id: str) -> dict:
    return dp.viec_studio(job_id) if job_id else {}


def _fb(run_dir: Path) -> dict:
    st = dp.doc_json(run_dir / "_facebook.json", {}) or {}
    out = {"status": st.get("status", "")}
    for v in (st.get("posted") or {}).values():
        t = v.get("fb_scheduled_for") or v.get("at")
        if t:
            out["luc"] = datetime.fromtimestamp(float(t)).isoformat(timespec="minutes")
    return out


def _video(run_dir: Path) -> Path | None:
    """Đúng file Studio sẽ đăng (dang_facebook.files_for): bản -edit nếu có, không thì bản ghép mới nhất
    (vd <tên>-x1.2.mp4 của mẹo giải pháp, <tên>-final.mp4 của người nói) – bỏ các clip cảnh canhNN_NN.mp4."""
    vids = sorted(run_dir.glob("*-edit.mp4")) or sorted(
        (f for f in run_dir.glob("*.mp4") if not re.match(r"^(canh\d+_\d+|_moi_\d+)\.mp4$", f.name)
         and not f.name.endswith(".tmp.mp4")), key=lambda f: f.stat().st_mtime, reverse=True)
    return vids[0] if vids else None


def ds_phieu(so_ngay: int = 3) -> list[dict]:
    qd = dp.doc_json(dp.QUYET_DINH, {}) or {}
    out = []
    for _, ds in dp.moi_lenh(so_ngay):
        for d in ds:
            if d.get("trang_thai") == "thu":
                continue
            p = dp.PAGES.get(d.get("page"), {})
            r = {k: d.get(k) for k in ("ma_lenh", "page", "gio_dang", "chu_de", "tieu_de", "trang_thai", "diem",
                                       "diem_noi_dung", "co_do", "loi_3_giay_dau", "ly_do", "ly_do_bo", "job_id",
                                       "anh_sua_lan", "so_sanh_2_ban", "lam_lai")}
            r.update(page_ten=p.get("name", d.get("page")), skill=p.get("skill", ""),
                     nhan=NHAN.get(d.get("trang_thai"), d.get("trang_thai")), quyet_dinh=qd.get(d.get("ma_lenh", "")),
                     duoc_quyet=d.get("trang_thai") in DUOC_QUYET and not d.get("anh_quyet_luc"))
            if d.get("kiem_kb"):
                r["kiem_kb"] = d["kiem_kb"]
            if d.get("trang_thai") in ("dang-lam", "viet-kb"):
                log = _studio_job(d.get("job_id", "")).get("log") or []
                r["tien_do"] = str(log[-1])[:160] if log else ""
            if d.get("run_dir"):
                run_dir = dp.STUDIO / d["run_dir"]
                r["run"] = run_dir.name
                r["co_video"] = bool(_video(run_dir))
                r["fb"] = _fb(run_dir)
                kq = dp.doc_json(dp.DUYET / f"{run_dir.name}.json", {}) or {}
                r["duyet"] = {k: kq.get(k) for k in ("diem_phan", "ly_do", "loi_can_sua", "caption_moi", "gop_y_studio",
                                                     "binh_luan_ghim_de_xuat", "cong", "hook_thuc_te", "do_tin_cay")}
            out.append(r)
    return sorted(out, key=lambda x: x.get("gio_dang") or "")


def khop() -> dict:
    return dp.khop()


def tong_quan() -> dict:
    chay = dp.cong_mo()
    studio = {"chay": chay}
    if chay:
        try:
            studio.update(hang_cho=dp.hang_cho(), tam_dung=dp.studio_tam_dung())
        except Exception as e:  # noqa: BLE001
            studio["loi"] = str(e)[:200]
    nk = dp.NHAT_KY / f"{datetime.now():%Y-%m-%d}.jsonl"
    chi = 0.0
    if nk.exists():
        for x in nk.read_text(encoding="utf-8").splitlines():
            try:
                chi += json.loads(x).get("chi_phi_usd") or 0
            except json.JSONDecodeError:
                pass
    tuan = sorted((dp.ROOT / "bao-cao" / "tuan").glob("*.md"), reverse=True) if (dp.ROOT / "bao-cao" / "tuan").exists() else []
    return {
        "bay_gio": datetime.now().isoformat(timespec="minutes"), "tu_dang": dp.tu_dang(), "dung": dp.dang_dung(),
        "studio": studio, "chi_phi_hom_nay": round(chi, 2), "khop": khop(),
        "pages": [{"key": k, "name": p["name"], "skill": p["skill"], "gio": p["gio"], "bat": p["bat"]}
                  for k, p in dp.PAGES.items()],
        "bao_cao_tuan": [f.name for f in tuan],
        "bao_cao": sorted([{"loai": "sang", "ten": f.name} for f in (dp.BAO_SANG.glob("20*.md") if dp.BAO_SANG.exists() else [])]
                          + [{"loai": "tuan", "ten": f.name} for f in tuan], key=lambda x: (x["ten"], x["loai"]), reverse=True),
        "phieu": ds_phieu(3),
    }


def chay_duyet():
    """Gọi 1 lượt duyệt ngay để áp quyết định của anh (đang có lượt khác chạy thì lượt hằng 15 phút sẽ áp)."""
    pyw = Path(dp.PY).with_name("pythonw.exe")
    subprocess.Popen([str(pyw), "-I", "-X", "utf8", str(dp.ROOT / "tools" / "dieu_phoi.py"), "duyet"], cwd=str(dp.ROOT),
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     creationflags=0x08000000 | 0x00000008)


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def _file(self, p: Path, ctype: str):
        size = p.stat().st_size
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        m = re.match(r"bytes=(\d*)-(\d*)", rng or "")
        if m:
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else size - 1
            elif m.group(2):
                start = max(0, size - int(m.group(2)))
            end = min(end, size - 1)
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        else:
            self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        with p.open("rb") as f:
            f.seek(start)
            left = end - start + 1
            try:
                while left > 0:
                    chunk = f.read(min(1 << 20, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
            except (ConnectionResetError, BrokenPipeError, ConnectionAbortedError):
                pass

    def _phieu(self, ma: str) -> dict | None:
        for _, ds in dp.moi_lenh(3):
            for d in ds:
                if d.get("ma_lenh") == ma:
                    return d
        return None

    def do_GET(self):
        LAN_CUOI[0] = time.time()
        u = urlparse(self.path)
        if u.path in ("/", "/index.html"):
            return self._file(WEB / "index.html", "text/html; charset=utf-8")
        if u.path == "/icon.png" and (WEB / "icon.png").exists():
            return self._file(WEB / "icon.png", "image/png")
        if u.path == "/api/tong-quan":
            return self._json(tong_quan())
        if u.path == "/api/bao-cao":
            ten = (parse_qs(u.query).get("f") or [""])[0]
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}\.md", ten):
                return self._json({"error": "tên file không hợp lệ"}, 400)
            loai = (parse_qs(u.query).get("loai") or ["tuan"])[0]
            p = (dp.BAO_SANG if loai == "sang" else dp.ROOT / "bao-cao" / "tuan") / ten
            return self._json({"ten": ten, "noi_dung": p.read_text(encoding="utf-8") if p.exists() else ""})
        m = re.fullmatch(r"/media/([\w\-]+)/(video|thumb|sheet)", u.path)
        if m:                                       # chỉ phục vụ file của video do em ra lệnh
            d = self._phieu(unquote(m.group(1)))
            if not d or not d.get("run_dir"):
                return self._json({"error": "không có"}, 404)
            run_dir = dp.STUDIO / d["run_dir"]
            p = {"video": _video(run_dir),
                 "thumb": next(iter(sorted(run_dir.glob("*-thumbnail.jpg"))), None),
                 "sheet": run_dir / "_soat" / "content-sheet.jpg"}[m.group(2)]
            if not p or not Path(p).exists():
                return self._json({"error": "chưa có file"}, 404)
            return self._file(Path(p), "video/mp4" if m.group(2) == "video" else "image/jpeg")
        return self._json({"error": "không có"}, 404)

    def do_POST(self):
        LAN_CUOI[0] = time.time()
        # chặn trang web lạ gửi lệnh (giống Studio): bắt buộc header riêng, Origin (nếu có) phải đúng máy này
        org = self.headers.get("Origin")
        if self.headers.get("X-App") != "quan-ly-fanpage" or (org and org.rstrip("/") not in
                                                               (f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}")):
            return self._json({"error": "Forbidden"}, 403)
        n = int(self.headers.get("Content-Length") or 0)
        if n > 200_000:
            return self._json({"error": "quá dài"}, 413)
        try:
            body = json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except (json.JSONDecodeError, UnicodeDecodeError):
            return self._json({"error": "JSON sai"}, 400)
        u = urlparse(self.path)
        if u.path == "/api/quyet-dinh":
            ma, hd = str(body.get("ma") or ""), body.get("hanh_dong")
            d = self._phieu(ma)
            if hd not in ("duyet", "bo", "sua") or not d:
                return self._json({"error": "thiếu mã phiếu hoặc hành động"}, 400)
            if d.get("trang_thai") not in DUOC_QUYET or d.get("anh_quyet_luc"):
                return self._json({"error": f"phiếu đang ở trạng thái '{NHAN.get(d.get('trang_thai'))}' – không duyệt/bỏ được"}, 409)
            if hd == "sua" and (int(d.get("anh_sua_lan") or 0) >= 2 or not str(body.get("ghi_chu") or "").strip()):
                return self._json({"error": "Sửa theo góp ý cần ghi góp ý, và mỗi video sửa tối đa 2 lần"}, 400)
            cap = str(body.get("caption") or "").strip()
            if hd == "duyet" and cap and (len(cap) < 80 or len(cap) > 2200):
                return self._json({"error": "caption phải dài 80–2.200 ký tự"}, 400)
            with GHI:
                qd = dp.doc_json(dp.QUYET_DINH, {}) or {}
                qd[ma] = {"hanh_dong": hd, "caption": cap, "ghi_chu": str(body.get("ghi_chu") or "")[:500],
                          "luc": datetime.now().isoformat(timespec="seconds")}
                dp.ghi_json(dp.QUYET_DINH, qd)
            chay_duyet()
            return self._json({"ok": True})
        if u.path == "/api/che-do":
            with GHI:
                ch = dp.doc_json(dp.CHE_DO, {}) or {}          # giữ các khoá khác (vd tu_dang_ngay)
                ch.update(tu_dang=bool(body.get("tu_dang")), doi_luc=datetime.now().isoformat(timespec="seconds"))
                dp.ghi_json(dp.CHE_DO, ch)
            return self._json({"ok": True, "tu_dang": dp.tu_dang()})
        if u.path == "/api/dung":
            if body.get("bat"):
                dp.DUNG.write_text(f"Anh bấm DỪNG trong app Quản lý Fanpage lúc {datetime.now():%d/%m/%Y %H:%M}\n",
                                   encoding="utf-8")
            else:
                dp.DUNG.unlink(missing_ok=True)
            return self._json({"ok": True, "dung": dp.dang_dung()})
        return self._json({"error": "không có"}, 404)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--idle-exit", type=int, default=3600, help="tự tắt sau N giây không ai mở app (0 = không tắt)")
    a = ap.parse_args()
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    if a.idle_exit:
        def canh():
            while True:
                time.sleep(60)
                if time.time() - LAN_CUOI[0] > a.idle_exit:
                    os._exit(0)
        threading.Thread(target=canh, daemon=True).start()
    print(f"App Quản lý Fanpage: http://127.0.0.1:{PORT}/", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()
