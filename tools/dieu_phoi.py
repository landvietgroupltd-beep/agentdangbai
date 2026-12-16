"""Bộ điều phối – Agent Quản lý Kênh làm tổng chỉ huy Studio (anh uỷ quyền 15/12/2026: "tự động làm tất cả, kết quả là page win").

Nguyên tắc an toàn:
  * Claude chạy nền (claude.exe -p) CHỈ được đọc file (Read/Glob/Grep) và trả JSON. Mọi việc ra tay (gửi lệnh tạo video,
    hẹn giờ đăng) do script này làm, qua API có sẵn của Studio (127.0.0.1:8765) – không sửa code/config Studio.
  * Cổng chặn trong code: nút DỪNG (file DUNG-TU-DONG.txt), chỉ page có bat=True, trần video/ngày, kiểm trùng 7 ngày trên
    cả hệ, điểm duyệt ≥ 75 (video ≥ 70), không cờ đỏ (thú y/sản phẩm/giá/AI/chữa bệnh…), chỉ đăng video do CHÍNH EM ra lệnh,
    hẹn giờ trên Facebook (≥ 25 phút sau), các page cách nhau ≥ 30 phút.
  * 6 page: 3 mẹo giải pháp (bật) + 3 người nói (skill nguoi-noi, đang tắt – chỉ chạy thử cho tới khi anh xác nhận).
  * Đầu mỗi vòng đọc lenh/tu-studio.md (phiên Studio báo lại); giao việc cho phiên Studio ở lenh/cho-studio.md.
  * Mọi việc ghi nhật ký: nhat-ky/<ngày>.jsonl.

Lệnh:
  dieu_phoi.py trang-thai
  dieu_phoi.py sang  [--khong-thu-so] [--thu]     # thu số → phân tích → kho hook → Claude lập lệnh → gửi Studio
  dieu_phoi.py duyet [--thu]                       # video em ra lệnh đã xong → Claude chấm → đạt thì hẹn giờ đăng
  dieu_phoi.py toi                                 # nhật ký ngày bao-cao/ngay/<ngày>.md (nội bộ, không báo anh)
  dieu_phoi.py tuan                                # thứ Hai 03:00: thu số tuần → báo cáo tuần + hướng đi tuần tới
--thu = chạy thử: làm hết trừ gửi lệnh/đăng.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timedelta
from datetime import time as dtime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDIO = Path(r"D:\Làm video AI\Làm video AI")
APP = "http://127.0.0.1:8765"
PY = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Python" / "Python312" / "python.exe"
DUNG = ROOT / "DUNG-TU-DONG.txt"
LENH = ROOT / "lenh"
DUYET = ROOT / "bao-cao" / "duyet"
NHAT_KY = ROOT / "nhat-ky"
KHOA = ROOT / "nhat-ky" / ".dang-chay.lock"

PAGES = {  # anh chốt 15/12/2026 (trong phiên này): "mỗi ngày 18 video, mỗi fanpage 1 video buổi sáng, trưa, tối"
    # = 6 page × 3 buổi. Mỗi buổi 6 page cách nhau đúng 30 phút; giữ nguyên 5 giờ cũ đã hẹn cho 16/12.
    # skill = style gửi Studio; bat = được tự ra lệnh + tự đăng thật (False: chỉ chạy trong chế độ --thu)
    #            sáng 06:15–08:45            trưa 11:00–13:30            tối 18:00–20:30
    "heo-khoe": {"aid": "1461480957047397", "name": "Heo Khỏe Mỗi Ngày", "gio": ["07:15", "13:30", "18:00"],
                 "skill": "giai-phap", "bat": True},
    "co-lai": {"aid": "1393563480517087", "name": "Nuôi Heo Có Lãi", "gio": ["07:45", "12:30", "18:30"],
               "skill": "giai-phap", "bat": True},
    "nai-khoe": {"aid": "1391578214050187", "name": "Thu Thảo - Nái Khỏe Con Đông", "gio": ["08:15", "13:00", "19:00"],
                 "skill": "giai-phap", "bat": True},
    "bi-kip": {"aid": "1498215826713805", "name": "Thu Thảo - Bí Kíp Chuồng Heo", "gio": ["06:45", "12:00", "19:30"],
               "skill": "nguoi-noi", "bat": True},
    "meo-nho": {"aid": "1485708091298319", "name": "Thu Thảo - Mẹo Nhỏ Lợi Lớn", "gio": ["08:45", "11:30", "20:00"],
                "skill": "nguoi-noi", "bat": True},
    "meo-365": {"aid": "1476843658849767", "name": "Thu Thảo - 365 Mẹo Chăn Nuôi", "gio": ["06:15", "11:00", "20:30"],
                "skill": "nguoi-noi", "bat": True},
}
PHUT_LAM = {"giai-phap": 65, "nguoi-noi": 95}   # viết kịch bản ~13 + em chốt ≤ 15 + tạo video (đo 12–15/12: 25–60 / 50–150)
CHE_DO = ROOT / "che-do.json"         # {"tu_dang": false} – app Quản lý Fanpage bật/tắt
QUYET_DINH = LENH / "quyet-dinh.json"  # app ghi quyết định của anh: {ma_lenh: {hanh_dong: duyet|bo|sua, caption, ghi_chu, luc}}
GOP_Y_ANH = LENH / "gop-y-anh.jsonl"   # sổ góp ý của anh – mọi bước ra lệnh/kiểm/duyệt đọc để học theo anh
TU_STUDIO = LENH / "tu-studio.md"     # phiên Studio báo lại (đăng tay, lỗi, đổi chuẩn) – đọc đầu mỗi vòng
CHO_STUDIO = LENH / "cho-studio.md"    # em giao việc cho phiên Studio


def tu_dang(d: dict | None = None) -> bool:
    """Mặc định CHỜ ANH DUYỆT trong app; anh bật "Tự đăng" thì video đạt tự hẹn giờ.
    `tu_dang_ngay` trong che-do.json = những NGÀY ĐĂNG anh cho em tự đăng video đạt (anh 15/12 ~18:05: "hôm nay thì
    không cần anh duyệt, cứ đăng như bình thường em thấy tốt là được, còn ngày mai anh sẽ duyệt lại trước khi đăng")."""
    ch = doc_json(CHE_DO, {}) or {}
    if ch.get("tu_dang"):
        return True
    if d and ch.get("tu_dang_den") and str(d.get("gio_dang", ""))[:16] <= str(ch["tu_dang_den"])[:16] \
            and str(d.get("gio_dang", ""))[:10] == str(ch["tu_dang_den"])[:10]:
        return True       # anh 16/12 ~08:50: "HÃY TIẾP TỤC LÀM ĐỂ ĐĂNG VIDEO CHO SÁNG NAY" – khe sáng hôm đó tự đăng video đạt
    return bool(d and str(d.get("gio_dang", ""))[:10] in (ch.get("tu_dang_ngay") or []))


def page_chay(thu: bool = False) -> dict:
    """Các page được ra lệnh lượt này: page bật; chạy thử thì tính cả page đang tắt."""
    return {k: p for k, p in PAGES.items() if p["bat"] or thu}


def tran_ngay(thu: bool = False) -> int:
    return sum(len(p["gio"]) for p in page_chay(thu).values())     # 5 video/ngày cho 3 page đang bật
NGUONG_DIEM = 75            # = mức DUYỆT của file 03, tính SAU khi em viết lại caption (chạy thử 15/12: video bình
NGUONG_VIDEO = 70           #   thường của Studio được 57–70 khi chấm khuôn caption/thumbnail cũ); video phải ≥ 70
NGUONG_NOI_DUNG = 75        # anh 15/12: "nội dung là yếu tố cốt lõi" – mẹo + lời (đúng, hữu ích, làm theo được) phải ≥ 75
# trạng thái anh quyết được trong app (Duyệt / Sửa theo góp ý / Bỏ)
DUOC_QUYET = ("cho-anh-duyet", "chon-1-trong-2", "cho-anh", "khong-dat")
CO_DO_CHAN = {"thu_y", "san_pham", "gia", "ai", "khieu_nai", "chua_benh", "ban_quyen", "trung_lap", "sai_vai"}
AN = 0x08000000             # CREATE_NO_WINDOW – chạy nền không bật cửa sổ đen
HANG_CHO_TOI_DA = 4          # Studio đang có ≥ 4 việc chờ/chạy thì chưa gửi thêm (lượt duyệt mỗi giờ gửi bù)
TRE_TOI_DA = 120             # video xong muộn: đăng trễ tối đa 120 phút so với giờ khe (thay vì dời sang ngày sau)
NHOM_KHE = 6                # mỗi lần hỏi Claude lập tối đa 6 phiếu (18 phiếu/lần thì chất lượng và kiểm trùng kém)


# ------------------------------------------------------------------ tiện ích
def bay_gio() -> datetime:
    return datetime.now()


def ghi_nhat_ky(viec: str, **kv):
    NHAT_KY.mkdir(parents=True, exist_ok=True)
    rec = {"luc": bay_gio().isoformat(timespec="seconds"), "viec": viec, **kv}
    with (NHAT_KY / f"{bay_gio():%Y-%m-%d}.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"[{rec['luc'][11:]}] {viec}: " + json.dumps(kv, ensure_ascii=False)[:400], flush=True)


def doc_json(p: Path, mac_dinh=None):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return mac_dinh


def ghi_json(p: Path, obj):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


def dang_dung() -> bool:
    return DUNG.exists()


# ------------------------------------------------------------------ Studio API
def cong_mo() -> bool:
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(("127.0.0.1", 8765)) == 0


def bat_studio() -> bool:
    """App Studio tự tắt sau 30 phút không ai dùng – bật lại đúng như lối tắt của anh (mo_app.pyw, không mở cửa sổ)."""
    if cong_mo():
        return True
    log = STUDIO / "yeu-cau" / "_log"
    log.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    cmd = [str(PY), "-I", "-u", str(STUDIO / "tools" / "app_server.py"), "--no-browser", "--idle-exit", "1800"]
    # 15/12 20:10: máy chủ bật từ trong task Task Scheduler bị Windows tắt theo khi task kết thúc/bị dừng (cùng "job").
    # 16/12: thêm CREATE_BREAKAWAY_FROM_JOB để máy chủ ra khỏi job của task; job không cho tách thì bật qua WMI
    # (tiến trình do WmiPrvSE tạo, không thuộc job của task); vẫn lỗi thì quay về cách cũ.
    with open(log / "server.out.txt", "a", encoding="utf-8") as out, open(log / "server.err.txt", "a", encoding="utf-8") as err:
        try:
            subprocess.Popen(cmd, cwd=str(STUDIO), stdout=out, stderr=err, stdin=subprocess.DEVNULL, env=env,
                             creationflags=0x08000000 | 0x00000008 | 0x01000000)
        except OSError:
            dong = subprocess.list2cmdline(cmd) + f' >> "{log / "server.out.txt"}" 2>> "{log / "server.err.txt"}"'
            ps = ("$r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{CommandLine='cmd.exe /c "
                  + dong.replace("'", "''") + "'; CurrentDirectory='" + str(STUDIO).replace("'", "''") + "'}; exit $r.ReturnValue")
            r = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, timeout=60,
                               creationflags=0x08000000)
            if r.returncode != 0:
                subprocess.Popen(cmd, cwd=str(STUDIO), stdout=out, stderr=err, stdin=subprocess.DEVNULL, env=env,
                                 creationflags=0x08000000 | 0x00000008)
    for _ in range(120):
        if cong_mo():
            ghi_nhat_ky("bật Studio")
            return True
        time.sleep(0.5)
    ghi_nhat_ky("LỖI bật Studio")
    bao_loi("bat-studio", "KHÔNG BẬT ĐƯỢC app Studio Video (cổng 8765). Video sẽ không được tạo/đăng cho tới khi Studio chạy lại. "
            "Anh xem giúp em máy tính còn bật, app Studio có lỗi gì không.")
    return False


def api(path: str, body: dict | None = None, timeout: int = 30):
    data = json.dumps(body, ensure_ascii=False).encode("utf-8") if body is not None else None
    # X-App: studio – header giao diện app dùng (app chặn POST thiếu header này để trang web lạ không gửi lệnh được)
    req = urllib.request.Request(APP + path, data=data, method="POST" if body is not None else "GET",
                                 headers={"Content-Type": "application/json; charset=utf-8", "X-App": "studio"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return json.loads(e.read().decode("utf-8"))
        except Exception:  # noqa: BLE001
            return {"error": f"HTTP {e.code}"}


def hang_cho() -> int:
    j = api("/api/jobs") or {}
    live = [x for x in j.get("jobs", []) if x.get("status") in ("waiting", "writing", "queued", "generating", "merging")]
    return len(live)


FLOW_TOI_DA = 4


def hang_flow() -> int:
    """Số việc Studio đã qua bước kịch bản, đang chờ lượt Flow / đang tạo / đang ghép."""
    j = api("/api/jobs") or {}
    return len([x for x in j.get("jobs", []) if x.get("status") in ("queued", "generating", "merging")])


def studio_tam_dung() -> str:
    """Lý do hàng chờ Studio đang TẠM DỪNG (vd HẾT CREDIT FLOW, 2 video lỗi liền) – rỗng nếu chạy bình thường."""
    q = (api("/api/jobs") or {}).get("queue") or {}
    return str(q.get("paused") or "")


def trung_phieu(chu_de: str, cac_phieu: list[dict]) -> str:
    """Trùng với phiếu khác CHƯA thành việc Studio (chờ gửi / vừa lập trong lượt)? kiem_trung.py không thấy các phiếu này."""
    sys.path.insert(0, str(ROOT / "tools"))
    import kiem_trung as kt  # noqa: PLC0415
    for p in cac_phieu:
        kw, bg = kt.tu_khoa(p.get("chu_de") or "")
        _, chung, trung = kt.so_sanh(chu_de, {"slug": False, "kw": kw, "bg": bg})
        if trung:
            return f"trùng phiếu {p.get('ma_lenh')} ({p.get('page')} {p.get('gio_dang')}): {p.get('chu_de')} – chung: {', '.join(chung)}"
    return ""


def phieu_chua_gui() -> list[dict]:
    """Phiếu đã lập, còn sống, chưa thành việc Studio (kiem_trung.py chưa thấy)."""
    return [d for _, ds in moi_lenh(3) for d in ds if d.get("trang_thai") == "cho-gui"]


def viec_studio(job_id: str) -> dict:
    return doc_json(STUDIO / "yeu-cau" / f"{job_id}.json", {}) or {}


def doc_tu_studio(so_dong: int = 40) -> list[str]:
    """Các dòng báo cáo mới nhất phiên Studio ghi ở lenh/tu-studio.md (đăng tay, lỗi, đổi chuẩn, xong lệnh)."""
    try:
        rows = [x.strip() for x in TU_STUDIO.read_text(encoding="utf-8").splitlines() if x.strip().startswith("- ")]
    except OSError:
        return []
    return rows[-so_dong:]


def lich_da_co(tu_luc: float | None = None) -> dict:
    """{asset_id: [timestamp,…]} – bài đã hẹn/sắp đăng trên cả 6 page (của ai cũng tính, để không xếp đè).
    Mặc định chỉ bài từ 1 giờ trước trở đi (xếp lịch); tu_luc = mốc khác (đếm bài đã đăng trong ngày)."""
    out = {p["aid"]: [] for p in PAGES.values()}
    now = time.time()
    moc = now - 3600 if tu_luc is None else tu_luc
    for d in (STUDIO / "ket-qua").iterdir():
        f = d / "_facebook.json"
        if not d.is_dir() or not f.exists():
            continue
        st = doc_json(f, {}) or {}
        for aid, v in (st.get("posted") or {}).items():
            t = v.get("fb_scheduled_for") or v.get("at") or 0
            if aid in out and t and float(t) > moc:
                out[aid].append(float(t))
        if st.get("status") in ("pending", "scheduled"):
            t = st.get("fb_at") or st.get("at") or now
            for aid in st.get("targets") or []:
                if aid in out:
                    out[aid].append(float(t))
    return out


# ------------------------------------------------------------------ Claude chạy nền (chỉ đọc)
def claude_exe() -> Path:
    base = Path(os.environ.get("USERPROFILE", "")) / ".vscode" / "extensions"
    cands = sorted(base.glob("anthropic.claude-code-*/resources/native-binary/claude.exe"), reverse=True)
    if not cands:
        raise RuntimeError("Không tìm thấy claude.exe (bản VS Code)")
    return cands[0]


def hoi_claude(prompt: str, timeout: int = 1500, tho: bool = False, max_turns: int = 40, web: bool = False) -> object:
    """Gửi prompt qua stdin; Claude chỉ có Read/Glob/Grep (web=True: thêm WebSearch/WebFetch để tự học – vẫn không
    ghi file, không chạy lệnh); trả về JSON lấy từ câu trả lời (tho=True: trả nguyên văn)."""
    tools = "Read,Glob,Grep" + (",WebSearch,WebFetch" if web else "")
    r = subprocess.run([str(claude_exe()), "-p", "--output-format", "json", "--allowedTools", tools,
                        "--max-turns", str(max_turns)], input=prompt, capture_output=True, text=True, encoding="utf-8",
                       creationflags=AN, cwd=str(ROOT), timeout=timeout)
    try:
        res = json.loads(r.stdout)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Claude không trả JSON: {r.stdout[-500:]} {r.stderr[-500:]}") from e
    ghi_nhat_ky("hỏi Claude", chi_phi_usd=round(res.get("total_cost_usd") or 0, 3), luot=res.get("num_turns"),
                loi=res.get("is_error"))
    txt = res.get("result") or ""
    if tho:
        return txt
    m = re.search(r"```(?:json)?\s*(.+?)```", txt, re.S)
    raw = m.group(1) if m else txt[min([i for i in (txt.find("["), txt.find("{")) if i >= 0] or [0]):]
    return json.loads(raw)


# ------------------------------------------------------------------ lệnh sản xuất
def file_lenh(ngay: str) -> Path:
    return LENH / f"{ngay}.json"


def moi_lenh(so_ngay: int = 3) -> list[tuple[Path, list]]:
    out = []
    for i in range(so_ngay):
        p = file_lenh((bay_gio() - timedelta(days=i)).strftime("%Y-%m-%d"))
        if p.exists():
            out.append((p, doc_json(p, []) or []))
    return out


def lich_ca_he(bo_ma: str = "") -> dict:
    """{asset_id: [timestamp]} = bài đã hẹn/đăng (lich_da_co) + phiếu lệnh còn sống (trừ phiếu `bo_ma`)."""
    da = lich_da_co()
    for _, ds in moi_lenh(3):
        for d in ds:
            if d.get("ma_lenh") == bo_ma:
                continue
            if d.get("trang_thai") not in ("loi", "khong-dat", "trung", "bo", "thu", "cho-anh", "anh-bo", "khong-dat-kb") \
                    and d.get("page") in PAGES:
                da.setdefault(PAGES[d["page"]]["aid"], []).append(datetime.fromisoformat(d["gio_dang"]).timestamp())
    return da


BUOI = ((dtime(6, 0), dtime(11, 0)), (dtime(11, 0), dtime(15, 0)), (dtime(17, 0), dtime(22, 30)))   # sáng · trưa · tối


def buoi_cua(t: datetime) -> int | None:
    for i, (a, b) in enumerate(BUOI):
        if a <= t.time() < b or (i == 2 and t.time() == b):
            return i
    return None


def buoi_da_co(page: str, ngay) -> set:
    """Các buổi (0 sáng, 1 trưa, 2 tối) của NGÀY đó mà page đã có bài đăng/đã hẹn trên Facebook."""
    moc = datetime.combine(ngay, dtime(0, 0)).timestamp()
    out = set()
    for x in lich_da_co(moc).get(PAGES[page]["aid"], []):
        t = datetime.fromtimestamp(x)
        if t.date() == ngay and buoi_cua(t) is not None:
            out.add(buoi_cua(t))
    return out


def buoi_bi_chiem(d: dict) -> bool:
    """Buổi của giờ đăng phiếu này đã có bài khác của cùng page (anh 16/12: "cần phải đăng đủ video vào 3 buổi")."""
    g = datetime.fromisoformat(d["gio_dang"])
    return buoi_cua(g) in buoi_da_co(d["page"], g.date())


def gio_tre(d: dict) -> datetime | None:
    """Video xong muộn: giờ đăng trễ sớm nhất (bây giờ + 30 phút, làm tròn 5 phút) nếu vẫn trong TRE_TOI_DA phút sau
    giờ khe và giữ được khoảng cách (cùng page ≥ 40 phút, khác page ≥ 30 phút). Không được thì None."""
    goc = datetime.fromisoformat(d["gio_dang"])
    t = bay_gio() + timedelta(minutes=30)
    t = (t + timedelta(minutes=(5 - t.minute % 5) % 5)).replace(second=0, microsecond=0)
    # 15/12 18:05: lưới tối dày (6 page cách nhau 30 phút) -> với luật "khác page ≥ 30 phút" video trễ KHÔNG chen được,
    # bị đẩy sang 2 ngày sau. Đăng trễ: (1) khe của phiếu khác ĐÃ QUA GIỜ mà chưa đăng thì không tính (nó cũng sẽ dời);
    # (2) khác page chỉ cần cách ≥ 15 phút. Cùng page vẫn ≥ 40 phút.
    da = lich_da_co()
    now_ts = bay_gio().timestamp()
    for _, ds in moi_lenh(3):
        for x in ds:
            if x.get("ma_lenh") == d.get("ma_lenh") or x.get("page") not in PAGES or x.get("trang_thai") in (
                    "loi", "khong-dat", "trung", "bo", "thu", "cho-anh", "anh-bo", "khong-dat-kb", "da-hen", "cho-studio-dang"):
                continue
            ts_x = datetime.fromisoformat(x["gio_dang"]).timestamp()
            if ts_x > now_ts:
                da.setdefault(PAGES[x["page"]]["aid"], []).append(ts_x)
    aid = PAGES[d["page"]]["aid"]
    han = goc + timedelta(minutes=TRE_TOI_DA)
    hom_nay = goc.date() == bay_gio().date()
    if hom_nay:   # anh 16/12: video hôm nay lên HÔM NAY, vào buổi (sáng/trưa/tối) page còn trống – tới 22:30
        han = max(han, datetime.combine(goc.date(), dtime(22, 30)))
        da_buoi = buoi_da_co(d["page"], goc.date())
    while t <= han:
        ts = t.timestamp()
        if hom_nay and (buoi_cua(t) is None or buoi_cua(t) in da_buoi):
            t += timedelta(minutes=5)
            continue
        if not any(abs(x - ts) < 40 * 60 for x in da.get(aid, [])) and \
                not any(abs(x - ts) < 15 * 60 for a, xs in da.items() if a != aid for x in xs):
            return t
        t += timedelta(minutes=5)
    return None


def khe_trong(tu: datetime, den: datetime, pages: dict | None = None) -> list[dict]:
    """Các giờ đăng trong khoảng [tu, den] chưa có bài (của em hoặc của ai): cùng page cách ≥ 40 phút,
    khác page cách ≥ 30 phút (CLAUDE.md việc 4 – phiên Studio từng đăng 6 bài trong 8 phút 15/12)."""
    da = lich_ca_he()
    out = []
    ngay = tu.date()
    while ngay <= den.date():
        for ten, p in (pages or PAGES).items():
            for g in p["gio"]:
                t = datetime.combine(ngay, datetime.strptime(g, "%H:%M").time())
                if not (tu <= t <= den):
                    continue
                if any(abs(x - t.timestamp()) < 40 * 60 for x in da.get(p["aid"], [])):
                    continue
                # anh 15/12 ~19:55: "cách 15 phút là đăng video một lần" – khác page cách ≥ 15 phút (trước: 30)
                if any(abs(x - t.timestamp()) < 15 * 60 for aid, xs in da.items() if aid != p["aid"] for x in xs):
                    continue
                out.append({"page": ten, "gio_dang": t.isoformat(timespec="minutes")})
        ngay += timedelta(days=1)
    return sorted(out, key=lambda k: k["gio_dang"])


def kiem_trung(chu_de: str) -> tuple[bool, str]:
    r = subprocess.run([str(PY), "-I", "-X", "utf8", str(ROOT / "tools" / "kiem_trung.py"), chu_de],
                       capture_output=True, text=True, encoding="utf-8", cwd=str(ROOT), creationflags=AN)
    return r.returncode == 1, r.stdout[:1500]


def viet_y_tuong(d: dict) -> str:
    """Phiếu lệnh -> đoạn ý tưởng theo mẫu Studio đang nhận (Khó khăn / Mẹo / Kết quả / GHI CHÚ)."""
    goi = d.get("goi_con_vat") or "heo"
    if PAGES[d["page"]]["skill"] == "nguoi-noi":
        # cùng mẫu ý tưởng anh gửi cho các video người nói (Khó khăn / Mẹo / Vì sao / Kết quả). Không gửi spec viết sẵn:
        # để bộ viết của Studio dựng khung 6 đoạn + cảnh trám và tự chấm (problems + clarity_check) – spec viết sẵn bỏ qua bước chấm đó.
        return (f"{d['tieu_de']}\n"
                f"Khó khăn: {d['kho_khan']}\n"
                f"Mẹo: {d['meo']}\n"
                f"Vì sao: {d.get('vi_sao') or ''}\n"
                f"Kết quả: {d['ket_qua']}\n\n"
                f"GHI CHÚ (Agent Quản lý Kênh ra lệnh {d['ma_lenh']}, kênh {PAGES[d['page']]['name']}): "
                f"đoạn 1 (hook) bám ý: \"{d['loi_3_giay_dau']}\" – con vật cụ thể + vấn đề nhìn thấy + cái giá phải trả. "
                f"Cảnh trám đầu tiên: {d['hinh_canh_1']} (cận, vấn đề rõ từ khung đầu). "
                f"Trong lời gọi con vật là '{goi}'. "
                f"Video phải có 1 thứ đáng gửi cho người cùng nuôi: {d.get('mon_dang_gui', 'một công thức ngắn dễ nhớ')}. "
                f"Người xem (người chăn nuôi, nông dân hộ nhỏ) đang gặp đúng chuyện này: {d.get('van_de_that', '')} – "
                f"nói như chính cảnh nhà họ. "
                f"Giữ đúng các con số ở trên, không thêm số khác. Không chẩn đoán bệnh, không nêu tên thuốc/liều.")
    return (f"{d['tieu_de']}\n"
            f"Khó khăn: {d['kho_khan']}\n"
            f"Mẹo: {d['meo']}\n"
            f"Kết quả: {d['ket_qua']}\n\n"
            f"GHI CHÚ (Agent Quản lý Kênh ra lệnh {d['ma_lenh']}): viết theo chuẩn mẹo giải pháp của kênh. "
            f"Câu mở cảnh 1 bám ý: \"{d['loi_3_giay_dau']}\" – nêu ngay con vật cụ thể + vấn đề nhìn thấy + cái giá phải trả. "
            f"Hình cảnh 1: {d['hinh_canh_1']} (quay CẬN, vấn đề rõ từ khung đầu). "
            f"Trong lời thoại gọi con vật là '{goi}'. "
            f"Video phải có 1 thứ đáng gửi cho người cùng nuôi: {d.get('mon_dang_gui', 'một con số tiền rõ ràng')}. "
            f"Người xem (người chăn nuôi, nông dân hộ nhỏ) đang gặp đúng chuyện này: {d.get('van_de_that', '')} – "
            f"nói như chính cảnh nhà họ. "
            f"Không chẩn đoán bệnh, không nêu tên thuốc/liều. Không trùng các video đã làm.")


def gui_lenh(d: dict, thu: bool) -> None:
    """Gửi 1 phiếu lệnh cho Studio (POST /api/jobs, đúng skill của page, page đúng vai) ở chế độ CHỈ VIẾT KỊCH BẢN
    (auto=false – anh 15/12: "phải xem lại và chốt thì hẵng tạo video"). Studio viết xong -> job "review" -> em chốt kịch bản
    (lam_duyet) -> POST /api/jobs/<id>/approve thì Studio mới tạo video trên Flow. Lần 2 = viết lại theo góp ý của em."""
    lan = int(d.get("kb_lan") or 0) + 1
    y = viet_y_tuong(d)
    if lan > 1 and d.get("gop_y_kb"):
        y += f"\n\nLẦN VIẾT TRƯỚC CHƯA ĐẠT (Agent Quản lý Kênh chấm) – lần này sửa đúng: {d['gop_y_kb']}"
    d["y_tuong_gui"] = y
    if thu or not PAGES[d["page"]]["bat"]:          # page đang tắt: không bao giờ gửi thật
        d["trang_thai"] = "thu"
        return
    r = api("/api/jobs", {"idea": y, "style": PAGES[d["page"]]["skill"], "page": PAGES[d["page"]]["aid"], "auto": False})
    job = (r or {}).get("job") or {}
    if job.get("id"):
        d.update(trang_thai="viet-kb", job_id=job["id"], kb_lan=lan, gui_luc=bay_gio().isoformat(timespec="seconds"))
    else:
        d.update(trang_thai="loi", ly_do_bo=str(r)[:300])


def co_the_lam_lai(d: dict, kq: dict) -> bool:
    """Anh 15/12: "em phải tự chủ động". Video trượt mà lời và mẹo tốt (nội dung ≥ 75), hỏng do hình,
    hoặc Studio làm lệch mẹo của phiếu, thì tự làm lại 1 lần. Cờ đỏ thật (thú y, sản phẩm…) thì không tự làm lại."""
    if d.get("lam_lai") or d.get("studio_dang"):
        return False
    co_do = set(kq.get("co_do") or []) - {"trung_lap"}       # trung_lap ở đây = Studio đổi mẹo trùng bài cũ
    lech = kq.get("lam_dung_lenh") is False
    nd = int(((kq.get("diem_phan") or {}).get("noi_dung")) or 0)
    return not co_do and (nd >= NGUONG_NOI_DUNG or lech)


def lam_lai(d: dict, kq: dict) -> None:
    """Đưa phiếu về hàng gửi, lần viết sau mang góp ý của lượt chấm video (sửa hình / giữ đúng mẹo). Lần viết lại này
    tính là lần kiểm kịch bản thứ 2 (cuối cùng) theo luật tối đa 2 lần kiểm của anh."""
    gop = []
    if kq.get("lam_dung_lenh") is False:
        gop.append(f"GIỮ ĐÚNG MẸO của phiếu lệnh, không đổi sang mẹo khác: {d.get('meo', '')}")
    gop += [str(x) for x in (kq.get("loi_can_sua") or [])][:6]
    gop.append("Mọi cảnh cùng MỘT chuồng, MỘT đàn (cùng cỡ, cùng số con), đồ vật giữ nguyên kiểu xuyên suốt; cảnh kết quả "
               "cho thấy đúng cách làm đã xong; video 25–30 giây.")
    d.update(trang_thai="cho-gui", lam_lai=1, kb_lan=1, gop_y_kb=" | ".join(gop)[:1800],
             run_dir_cu=d.get("run_dir"), job_id_cu=d.get("job_id"), diem_lan_dau=kq.get("diem"))
    d.pop("run_dir", None)
    ghi_nhat_ky("tự làm lại video (lời/mẹo tốt, hình hỏng hoặc lệch mẹo)", ma=d["ma_lenh"], gio=d.get("gio_dang"),
                gop_y=d["gop_y_kb"][:200])


def diem_ban(kq: dict) -> tuple:
    """Xếp hạng 1 bản video: bản có cờ đỏ xếp cuối; rồi qua cổng nội dung (≥ 75) trước; rồi điểm video (hình – thứ hay
    hỏng); rồi điểm tổng; rồi điểm nội dung."""
    dp_ = kq.get("diem_phan") or {}
    nd, vd = int(dp_.get("noi_dung") or 0), int(dp_.get("video") or 0)
    return (not kq.get("co_do"), nd >= NGUONG_NOI_DUNG, vd, int(kq.get("diem") or 0), nd)


def chon_ban_tot(d: dict, kq_moi: dict) -> None:
    """Bản làm lại vẫn chưa đạt: DỪNG (không làm lần 3), so 2 bản, giữ bản phù hợp hơn để anh duyệt."""
    cu = Path(d["run_dir_cu"]).name
    kq_cu = doc_json(DUYET / f"{cu}.json", {}) or {}
    moi = Path(d["run_dir"]).name
    chon_cu = bool(kq_cu) and diem_ban(kq_cu) > diem_ban(kq_moi)
    tot, kq_tot = (d["run_dir_cu"], kq_cu) if chon_cu else (d["run_dir"], kq_moi)
    d["so_sanh_2_ban"] = {
        "ban_1": {"run": cu, "diem": kq_cu.get("diem"), "diem_phan": kq_cu.get("diem_phan"), "co_do": kq_cu.get("co_do")},
        "ban_2": {"run": moi, "diem": kq_moi.get("diem"), "diem_phan": kq_moi.get("diem_phan"), "co_do": kq_moi.get("co_do")},
        "chon": "ban_1" if chon_cu else "ban_2"}
    d.update(run_dir_bo=d["run_dir_cu"] if not chon_cu else d["run_dir"], run_dir=tot, trang_thai="chon-1-trong-2",
             diem=kq_tot.get("diem"), diem_noi_dung=int(((kq_tot.get("diem_phan") or {}).get("noi_dung")) or 0),
             co_do=kq_tot.get("co_do") or [])
    ghi_nhat_ky("làm 2 lần vẫn chưa đạt – dừng, chọn bản tốt hơn", ma=d["ma_lenh"], chon=d["so_sanh_2_ban"]["chon"],
                ban_1=kq_cu.get("diem"), ban_2=kq_moi.get("diem"))


def ghi_gop_y_anh(d: dict, q: dict) -> None:
    """Mọi quyết định + góp ý của anh vào sổ GOP_Y_ANH, để lần ra lệnh / kiểm kịch bản / duyệt sau học theo gu của anh,
    và đo độ khớp giữa em chấm và anh duyệt (anh 15/12: "khi nào anh cảm thấy ok thì em hãy chạy tự động")."""
    kq = doc_json(DUYET / f"{Path(d.get('run_dir') or '_').name}.json", {}) or {}
    dong = {"luc": q.get("luc"), "ma": d.get("ma_lenh"), "page": d.get("page"), "chu_de": d.get("chu_de"),
            "em_cham": {"diem": kq.get("diem"), "noi_dung": (kq.get("diem_phan") or {}).get("noi_dung"),
                        "em_cho_dat": d.get("trang_thai") == "cho-anh-duyet"},
            "anh": q.get("hanh_dong"), "ghi_chu": (q.get("ghi_chu") or "").strip(),
            "anh_sua_caption": bool((q.get("caption") or "").strip()
                                    and (q.get("caption") or "").strip() != (kq.get("caption_moi") or "").strip())}
    GOP_Y_ANH.parent.mkdir(parents=True, exist_ok=True)
    with GOP_Y_ANH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(dong, ensure_ascii=False) + "\n")


def gop_y_anh_gan_day(n: int = 40) -> list[dict]:
    if not GOP_Y_ANH.exists():
        return []
    ds = []
    for dong in GOP_Y_ANH.read_text(encoding="utf-8").splitlines()[-n:]:
        try:
            ds.append(json.loads(dong))
        except json.JSONDecodeError:
            pass
    return ds


def khoi_gop_y_anh(n: int = 30) -> str:
    ds = [x for x in gop_y_anh_gan_day(n) if x.get("ghi_chu") or x.get("anh") != "duyet"
          or not x["em_cham"].get("em_cho_dat")]
    if not ds:
        return ""
    return ("\n## Góp ý và quyết định gần đây của ANH (chủ kênh) – chấm theo đúng gu này\n"
            "Anh bỏ hay sửa video nào, vì sao, thì lỗi tương tự phải bị bắt ở đây. Góp ý của anh thắng tiêu chí chung.\n"
            "```json\n" + json.dumps(ds, ensure_ascii=False, indent=1) + "\n```\n")


def sua_theo_anh(d: dict, q: dict) -> None:
    """Anh bấm "Sửa theo góp ý": làm lại video, góp ý của anh đứng đầu và là luật cứng cho lần viết sau.
    Tối đa 2 lần anh yêu cầu sửa trên một phiếu (tránh tốn credit vô hạn); lần 3 anh cần bấm Duyệt hoặc Bỏ."""
    kq = doc_json(DUYET / f"{Path(d.get('run_dir') or '_').name}.json", {}) or {}
    n = int(d.get("anh_sua_lan") or 0) + 1
    gop = [f"ANH (CHỦ KÊNH) YÊU CẦU SỬA – BẮT BUỘC LÀM ĐÚNG: {(q.get('ghi_chu') or '').strip()}"]
    gop += [str(x) for x in (kq.get("loi_can_sua") or [])][:4]
    d.update(trang_thai="cho-gui", lam_lai=1, kb_lan=1, gop_y_kb=" | ".join(gop)[:1800], anh_sua_lan=n,
             anh_sua_luc=q.get("luc"), run_dir_cu=d.get("run_dir"), job_id_cu=d.get("job_id"))
    d.pop("run_dir", None)
    if q.get("caption"):
        d["caption_anh"] = q["caption"].strip()


def cham_video(d: dict, job: dict) -> dict:
    """Chấm video thành phẩm (có lưu: đã chấm run này thì dùng lại)."""
    run_dir = STUDIO / d["run_dir"]
    kq_f = DUYET / f"{run_dir.name}.json"
    kq = doc_json(kq_f)
    if kq:
        return kq
    prompt = (ROOT / "tu-chay" / "duyet.md").read_text(encoding="utf-8") + \
        "\n\n## Phiếu lệnh\n```json\n" + json.dumps(d, ensure_ascii=False, indent=1) + "\n```\n" + \
        "\n## Tài liệu video\n```json\n" + json.dumps(tai_lieu_duyet(run_dir, job), ensure_ascii=False,
                                                       indent=1) + "\n```\n" + khoi_gop_y_anh()
    kq = hoi_claude(prompt)
    kq["luc"] = bay_gio().isoformat(timespec="seconds")
    ghi_json(kq_f, kq)
    return kq


def cham_song_song(thu: bool) -> None:
    """Anh 15/12 19:15: "đồng thời mọi việc thì mới nhanh được". Trước vòng duyệt tuần tự, chạy CÙNG LÚC (tối đa 4) mọi
    lần hỏi Claude đang chờ: chốt kịch bản các job Studio viết xong + chấm các video vừa làm xong. Kết quả lưu file, vòng
    tuần tự phía sau chỉ đọc lại (không hỏi Claude lần nữa)."""
    from concurrent.futures import ThreadPoolExecutor  # noqa: PLC0415
    viec = []
    for _, ds in moi_lenh(3):
        for d in ds:
            tt = d.get("trang_thai")
            if tt == "viet-kb" and not dang_dung():
                if giu_hang() and not d.get("gio_dang", "").startswith(bay_gio().strftime("%Y-%m-%d")):
                    continue
                job = viec_studio(d.get("job_id", ""))
                if job.get("status") == "review" and job.get("plan") and not kb_da_cham(d):
                    viec.append(("kb", dict(d), job))
            elif tt in ("dang-lam", "cho-duyet"):
                job = viec_studio(d.get("job_id", ""))
                rd = d.get("run_dir") or (job.get("run_dir") if job.get("status") == "done" else None)
                if rd and not (DUYET / f"{Path(rd).name}.json").exists():
                    viec.append(("video", dict(d, run_dir=rd), job))
    if len(viec) < 2:
        return                                            # 0–1 việc: để vòng tuần tự làm như thường
    ghi_nhat_ky("chấm song song", so_viec=len(viec), ds=[f"{k}:{d['ma_lenh']}" for k, d, _ in viec])
    def _lam(v):
        k, d, job = v
        try:
            return kiem_kich_ban(d, job) if k == "kb" else cham_video(d, job)
        except Exception as e:  # noqa: BLE001 – lỗi 1 việc: vòng tuần tự sẽ thử lại việc đó
            ghi_nhat_ky("chấm song song lỗi", ma=d["ma_lenh"], loi=str(e)[:200])
            return None
    with ThreadPoolExecutor(max_workers=4) as ex:
        list(ex.map(_lam, viec))


def kb_da_cham(d: dict) -> dict:
    """Kết quả kiểm kịch bản đã có cho ĐÚNG job hiện tại của phiếu (lưu từ lượt chấm song song)."""
    kq = doc_json(DUYET / "kich-ban" / f"{d['ma_lenh']}-lan{d.get('kb_lan', 1)}.json", {}) or {}
    return kq if kq.get("job") == d.get("job_id") else {}


def kiem_kich_ban(d: dict, job: dict) -> dict:
    """Lần kiểm kịch bản (tối đa 2 lần/video): Claude đọc kịch bản Studio vừa viết, so với phiếu lệnh."""
    cu = kb_da_cham(d)
    if cu:
        return cu
    prompt =(ROOT / "tu-chay" / "kiem-kich-ban.md").read_text(encoding="utf-8") + \
        "\n\n## Phiếu lệnh\n```json\n" + json.dumps({k: v for k, v in d.items() if k not in ("y_tuong_gui",)},
                                                     ensure_ascii=False, indent=1) + "\n```\n" + \
        f"\n## Kịch bản Studio vừa viết (lần {d.get('kb_lan', 1)})\n- kich_ban: {STUDIO / job['plan']}\n" + \
        f"- skill: {PAGES[d['page']]['skill']}\n- nhật ký Studio (cuối): {json.dumps((job.get('log') or [])[-8:], ensure_ascii=False)}\n" + \
        khoi_gop_y_anh()
    kq = hoi_claude(prompt, timeout=900, max_turns=20)
    if not isinstance(kq, dict):
        raise RuntimeError("Claude không trả kết quả kiểm kịch bản")
    kq["luc"] = bay_gio().isoformat(timespec="seconds")
    kq["job"] = d.get("job_id")
    ghi_json(DUYET / "kich-ban" / f"{d['ma_lenh']}-lan{d.get('kb_lan', 1)}.json", kq)
    return kq


def chu_de_7_ngay() -> list[str]:
    sys.path.insert(0, str(ROOT / "tools"))
    import kiem_trung as kt  # noqa: PLC0415
    return [f"{time.strftime('%d/%m %H:%M', time.localtime(r['t']))} · {r['page']} · {r['chu_de'][:90]}"
            for r in sorted(kt.bai_gan_day(7), key=lambda r: r["t"])]


def lam_sang(khong_thu_so: bool, thu: bool, toi_nay: bool = False):
    """toi_nay=True (anh 15/12 16:30 "cho chạy thử video cho tối nay"): chỉ các khe từ bây giờ + 60 phút tới 21:00
    hôm nay, gửi ngay (hàng chờ tối đa 8), không tính trần ngày."""
    if dang_dung():
        ghi_nhat_ky("DỪNG – có file DUNG-TU-DONG.txt, không ra lệnh")
        return
    if not bat_studio():
        return
    if not khong_thu_so:
        thu_so()
    hom_nay = bay_gio().strftime("%Y-%m-%d")
    pages = page_chay(thu)
    # Anh 15/12: "luôn phải đủ 3 video 1 ngày mỗi page, sáng - trưa - tối". Trần thật là SỐ KHE TRỐNG (khe_trong chỉ
    # trả khe chưa có bài/phiếu sống), nên phiếu hỏng được thay. Trần an toàn chống chạy vô hạn: 2 × số khe/ngày.
    tran = 2 * tran_ngay(thu)
    da_ra = sum(1 for p, ds in moi_lenh(1) if p.name.startswith(hom_nay) for d in ds if d.get("trang_thai") != "thu")
    if da_ra >= tran and not toi_nay:
        ghi_nhat_ky("CHẠM TRẦN AN TOÀN phiếu/ngày – kiểm lại vì sao hỏng nhiều", da_ra=da_ra, tran=tran)
        bao_loi(f"tran-{hom_nay}", f"Hôm nay em đã lập {da_ra} phiếu (trần an toàn {tran}) vì hỏng nhiều – em NGỪNG lập phiếu thay "
                "để tránh tốn credit. Một số khe có thể thiếu video. Em sẽ xem nguyên nhân trong báo cáo sáng.", 24)
        return
    toi_da = 8 if toi_nay else HANG_CHO_TOI_DA
    if toi_nay:
        tu = bay_gio() + timedelta(minutes=60)
        khe_all = khe_trong(tu, bay_gio().replace(hour=21, minute=0), pages)
    else:
        # khe sớm nhất làm kịp: ≥ 3 giờ, và ≥ thời gian Studio làm hết hàng chờ hiện có + 1 giờ
        q_now = hang_cho()
        tu = bay_gio() + max(timedelta(hours=2), timedelta(minutes=q_now * 35 + 95))
        khe_all = khe_trong(tu, den_lap(tu), pages)[: tran - da_ra]
    if not khe_all:
        ghi_nhat_ky("không còn giờ đăng trống trong 24 giờ tới", tu=tu.isoformat(timespec="minutes"))
        return
    tu_studio = doc_tu_studio()
    ngu_canh = {
        "bay_gio": bay_gio().isoformat(timespec="minutes"),
        "khe_can_lenh": [],
        "skill_tung_page": {k: p["skill"] for k, p in pages.items()},
        "thoi_su": (api("/api/thoi-su") or {}),
        "kho_hook": "du-lieu/kho-hook.csv",
        "chu_de_7_ngay": chu_de_7_ngay(),
        "bao_cao_tu_studio": tu_studio,     # lenh/tu-studio.md: video anh bảo đăng tay, lỗi, đổi chuẩn
        "gop_y_anh": gop_y_anh_gan_day(40),  # anh duyệt/bỏ/sửa + góp ý – LUẬT CAO NHẤT về gu nội dung
        "bao_cao_so_lieu_moi_nhat": str(max((ROOT / "bao-cao").glob("so-lieu-*.md"), default="")),
    }
    if tu_studio:
        ghi_nhat_ky("đọc tu-studio.md", so_dong=len(tu_studio), moi_nhat=tu_studio[-1][:200])
    f = LENH / f"thu-{hom_nay}.json" if thu else file_lenh(hom_nay)     # chạy thử ghi file riêng, không lẫn lệnh thật
    ds = doc_json(f, []) or []
    # van_de_that: anh dặn 15/12 "hãy luôn nhớ" – vấn đề người chăn nuôi/nông dân đang gặp, có bằng chứng
    can = {"page", "gio_dang", "tieu_de", "kho_khan", "meo", "ket_qua", "loi_3_giay_dau", "hinh_canh_1", "chu_de", "van_de_that"}
    tam_dung = studio_tam_dung() or ("đang đợi Studio rảnh để thu số thứ Hai" if CHO_THU_SO.exists() else "")
    if tam_dung:
        ghi_nhat_ky("Studio đang TẠM DỪNG – lập phiếu nhưng chưa gửi", ly_do=tam_dung[:200])
    song = phieu_chua_gui() + ([d for d in ds if d.get("trang_thai") == "cho-gui"] if thu else [])
    # mỗi nhóm ≤ 6 khe liền nhau theo giờ (≈ 1 buổi của 6 page) = 1 lần hỏi Claude; phiếu nhóm trước đưa vào ngữ cảnh nhóm sau
    for i in range(0, len(khe_all), NHOM_KHE):
        khe = khe_all[i:i + NHOM_KHE]
        ngu_canh["khe_can_lenh"] = khe
        ngu_canh.pop("phieu_bi_trung_vong_truoc", None)
        bi_trung: list[dict] = []
        for vong in (1, 2):               # vòng 2: chỉ các khe bị trùng, nhờ Claude đổi chủ đề khác (1 lần)
            if vong == 2:
                if not bi_trung:
                    break
                khe = [{"page": d["page"], "gio_dang": d["gio_dang"]} for d in bi_trung]
                ngu_canh["khe_can_lenh"] = khe
                ngu_canh["phieu_bi_trung_vong_truoc"] = [{"page": d["page"], "chu_de": d["chu_de"],
                                                          "trung_voi": d.get("ly_do_bo", "")[:400]} for d in bi_trung]
            ngu_canh["chu_de_7_ngay"] = chu_de_7_ngay()
            ngu_canh["phieu_da_lap_chua_dang"] = [f"{d.get('gio_dang', '')[5:]} · {d.get('page')} · {d.get('chu_de')}"
                                                 for d in song]     # cũng KHÔNG được trùng
            prompt = (ROOT / "tu-chay" / "lenh.md").read_text(encoding="utf-8") + \
                ("\n\n**Vòng 2:** các phiếu ở `phieu_bi_trung_vong_truoc` bị trùng – chọn chủ đề KHÁC HẲN (vấn đề khác, "
                 "nguyên liệu khác) cho đúng các khe này." if vong == 2 else "") + \
                "\n\n## Ngữ cảnh lượt này (JSON)\n```json\n" + json.dumps(ngu_canh, ensure_ascii=False, indent=1)[:30000] + "\n```\n"
            lenh = hoi_claude(prompt)
            if not isinstance(lenh, list):
                raise RuntimeError("Claude không trả danh sách phiếu lệnh")
            khe_set = {(k["page"], k["gio_dang"]) for k in khe}
            bi_trung = []
            for d in lenh:
                d["ma_lenh"] = f"{hom_nay}-{d.get('page', '?')}-{len(ds) + 1}"
                d["tao_luc"] = bay_gio().isoformat(timespec="seconds")
                thieu = can - set(d) | ({"vi_sao"} - set(d) if PAGES.get(d.get("page"), {}).get("skill") == "nguoi-noi" else set())
                if thieu or d.get("page") not in pages or (d.get("page"), d.get("gio_dang")) not in khe_set:
                    d["trang_thai"] = "bo"
                    d["ly_do_bo"] = f"thiếu {sorted(thieu)} hoặc sai page/giờ"
                elif set(d.get("co_do") or []) & CO_DO_CHAN:
                    d["trang_thai"] = "bo"
                    d["ly_do_bo"] = f"cờ đỏ {d['co_do']}"
                else:
                    trung, chi_tiet = kiem_trung(d["chu_de"])
                    if not trung:
                        chi_tiet = trung_phieu(d["chu_de"], song)
                        trung = bool(chi_tiet)
                    if trung:
                        d["trang_thai"] = "trung"
                        d["ly_do_bo"] = chi_tiet[:600]
                        bi_trung.append(d)
                    elif tam_dung or hang_cho() >= toi_da:   # đo hàng chờ THẬT mỗi lần – gửi bù ở lượt duyệt
                        d["trang_thai"] = "cho-gui"
                    else:
                        gui_lenh(d, thu)
                    if d["trang_thai"] in ("cho-gui", "dang-lam", "thu"):
                        song.append(d)
                ds.append(d)
                khe_set.discard((d.get("page"), d.get("gio_dang")))
                ghi_nhat_ky("phiếu lệnh", ma=d["ma_lenh"], vong=vong, page=d.get("page"), gio=d.get("gio_dang"),
                            chu_de=d.get("chu_de"), trang_thai=d["trang_thai"], ly_do=d.get("ly_do_bo", "")[:200])
            ghi_json(f, ds)
    if toi_nay:
        gui_bu(thu, toi_da=toi_da)        # các phiếu tối nay đã lập trước (đang chờ gửi) – vào hàng sau phiếu giờ sớm hơn


def luot_moi_nhat(nhe: bool = False) -> Path | None:
    """Lượt thu số mới nhất có bảng Nội dung. nhe=False: chỉ lượt ĐẦY ĐỦ (báo cáo tuần); nhe=True: cả lượt gọn mỗi sáng."""
    goc = ROOT / "du-lieu" / "tu-dong"
    ds = [d for d in goc.iterdir() if d.is_dir() and (d / "bs-noi-dung.csv").exists() and (nhe or not d.name.endswith("_nhe"))]
    return max(ds, key=lambda d: d.name, default=None)


# ------------------------------------------------------------------ báo cáo sáng (việc nhỏ, mỗi ngày)
BAO_SANG = ROOT / "bao-cao" / "sang"
NHAN_TT = {"cho-gui": "chờ gửi Studio", "viet-kb": "Studio viết kịch bản", "dang-lam": "đang tạo video",
           "cho-duyet": "em đang chấm", "cho-anh-duyet": "CHỜ ANH DUYỆT", "chon-1-trong-2": "CHỜ ANH DUYỆT (bản tốt hơn của 2 lần)",
           "cho-anh": "cờ đỏ – chờ anh", "khong-dat": "chưa đạt – chờ anh", "dat-cho-dang": "đang hẹn giờ",
           "da-hen": "đã hẹn giờ trên Facebook", "cho-studio-dang": "Studio đang chờ đăng (chưa lên Facebook)",
           "loi-dang": "lỗi hẹn đăng"}
GIO_BAO_SANG = (6, 30)     # viết báo cáo sáng từ 06:30; chờ số liệu mới nhất tới 08:00 rồi viết bằng số đang có


def thu_so_nhe() -> Path | None:
    """Anh 15/12: "mỗi buổi sáng em sẽ cập nhật tình hình, số liệu kênh 1 lần". Lượt GỌN (Tổng quan + Nội dung 6 page,
    ~6–8 phút), 1 lượt/ngày, chỉ khi Studio rảnh hẳn (dùng chung Cốc Cốc 9333). Trả thư mục lượt hôm nay nếu có."""
    hom_nay = bay_gio().strftime("%Y%m%d")
    goc = ROOT / "du-lieu" / "tu-dong"
    co = [d for d in goc.glob(f"{hom_nay}_*") if d.is_dir() and (d / "bs-noi-dung.csv").exists()]
    if co:
        return max(co, key=lambda d: d.name)
    if not cong_mo() or hang_cho():
        return None
    tt = ROOT / "tools"
    r = subprocess.run([str(PY), "-I", "-X", "utf8", str(tt / "thu_thap_fb.py"), "thu-thap", "--nhe"], capture_output=True,
                       creationflags=AN, text=True, encoding="utf-8", cwd=str(ROOT), timeout=1800)
    m = re.search(r"Lưu ở: (.+)", r.stdout)
    ghi_nhat_ky("thu số gọn buổi sáng", ok=r.returncode == 0, duoi=r.stdout[-200:])
    if not m:
        return None
    luot = Path(m.group(1).strip())
    subprocess.run([str(PY), "-I", "-X", "utf8", str(tt / "doc_insights.py"), str(luot)], capture_output=True,
                   creationflags=AN, text=True, encoding="utf-8", cwd=str(ROOT), timeout=600)
    return luot if (luot / "bs-noi-dung.csv").exists() else None


def _dem_nhat_ky(ngay: str) -> dict:
    f = NHAT_KY / f"{ngay}.jsonl"
    dem: dict = {"chi_phi_claude_usd": 0.0}
    if not f.exists():
        return dem
    for dong in f.read_text(encoding="utf-8").splitlines():
        try:
            x = json.loads(dong)
        except json.JSONDecodeError:
            continue
        dem["chi_phi_claude_usd"] += x.get("chi_phi_usd") or 0
        v = x.get("viec", "")
        if v == "duyệt":
            v = "duyệt video – đạt" if x.get("dat") else "duyệt video – chưa đạt"
        if v != "hỏi Claude":
            dem[v] = dem.get(v, 0) + 1
    dem["chi_phi_claude_usd"] = round(dem["chi_phi_claude_usd"], 2)
    return dem


def bao_sang(thu: bool = False) -> None:
    """Báo cáo SÁNG – việc nhỏ (khác báo cáo thứ Hai – việc lớn bao quát). Mục tiêu cuối cùng: 1 fanpage win."""
    hom_nay = bay_gio().strftime("%Y-%m-%d")
    out = BAO_SANG / f"{hom_nay}.md"
    if out.exists() and not thu:
        return
    hq = (bay_gio() - timedelta(days=1)).strftime("%Y-%m-%d")
    da = lich_da_co(tu_luc=datetime.combine(bay_gio().date() - timedelta(days=1), dtime(0, 0)).timestamp())
    dang_hom_qua = {}
    for k, p in PAGES.items():
        gio = sorted(datetime.fromtimestamp(x).strftime("%H:%M") for x in da.get(p["aid"], [])
                     if datetime.fromtimestamp(x).strftime("%Y-%m-%d") == hq)
        dang_hom_qua[k] = {"so_bai": len(gio), "can": len(p["gio"]), "gio": gio}
    khe_hom_nay = {k: [] for k in PAGES}
    for _, ds in moi_lenh(2):
        for d in ds:
            if d.get("gio_dang", "").startswith(hom_nay) and d.get("page") in khe_hom_nay and d.get("trang_thai") not in (
                    "thu", "bo", "trung", "loi", "khong-dat-kb", "anh-bo"):
                khe_hom_nay[d["page"]].append(f"{d['gio_dang'][11:]} {NHAN_TT.get(d['trang_thai'], d['trang_thai'])}")
    luot = luot_moi_nhat(nhe=True)
    cac_luot = sorted((d for d in (ROOT / "du-lieu" / "tu-dong").iterdir()
                       if d.is_dir() and (d / "bs-noi-dung.csv").exists()), key=lambda d: d.name)
    ngu_canh = {
        "bay_gio": bay_gio().isoformat(timespec="minutes"), "hom_qua": hq,
        "page_chu_luc": "co-lai (Nuôi Heo Có Lãi) – xem tu-chay/lenh.md mục MỤC TIÊU CUỐI CÙNG",
        "pages": {k: p["name"] for k, p in PAGES.items()},
        "dang_hom_qua_moi_page": dang_hom_qua,
        "khe_hom_nay_moi_page": khe_hom_nay,
        "viec_trong_may_hom_qua": _dem_nhat_ky(hq),
        "anh_dong_y_voi_em": khop(),
        "gop_y_anh_hom_qua": [x for x in gop_y_anh_gan_day(100) if str(x.get("luc", "")).startswith(hq)],
        "studio_tam_dung": studio_tam_dung() if cong_mo() else "Studio đang tắt",
        "so_lieu_moi_nhat": str(luot) if luot else "",
        "so_lieu_lan_truoc": str(cac_luot[-2]) if len(cac_luot) >= 2 else "",
        "lay_so_hom_nay": bool(luot and luot.name.startswith(bay_gio().strftime("%Y%m%d"))),
        "huong_di_tuan": str(HUONG_TUAN) if HUONG_TUAN.exists() else "",
    }
    prompt = (ROOT / "tu-chay" / "bao-sang.md").read_text(encoding="utf-8") + \
        "\n\n## Ngữ cảnh (JSON)\n```json\n" + json.dumps(ngu_canh, ensure_ascii=False, indent=1)[:20000] + "\n```\n"
    txt = hoi_claude(prompt, timeout=1200, tho=True, max_turns=30).strip()
    m = re.search(r"```(?:markdown|md)?\s*(#.+?)```", txt, re.S)
    txt = (m.group(1) if m else txt[txt.find("#"):] if "#" in txt else txt).strip()
    if thu:
        out = BAO_SANG / f"thu-{hom_nay}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(txt + "\n", encoding="utf-8")
    ghi_nhat_ky("báo cáo sáng", file=str(out.relative_to(ROOT)), so_lieu=ngu_canh["so_lieu_moi_nhat"][-30:])
    tom = next((l.strip("-* ").strip() for l in txt.splitlines() if l.strip() and not l.startswith("#")), "")
    if not thu:
        bao_anh_chu("Quản lý Fanpage – báo cáo sáng " + bay_gio().strftime("%d/%m"), tom[:250] or "Đã có báo cáo sáng")


def sang_nho(thu: bool) -> None:
    """Gọi từ lượt duyệt 15 phút: 00:30–08:00 thử thu số gọn lúc Studio rảnh; từ 06:30 viết báo cáo sáng (đợi số
    hôm nay tới 08:00). Thứ Hai không viết bản sáng – báo cáo tuần (03:00) đã bao quát."""
    if thu or dang_dung():
        return
    now = bay_gio()
    hom_nay = now.strftime("%Y-%m-%d")
    if now.weekday() == 0 and (ROOT / "bao-cao" / "tuan" / f"{hom_nay}.md").exists():
        return
    if (BAO_SANG / f"{hom_nay}.md").exists() or not (dtime(0, 30) <= now.time() < dtime(11, 0)):
        return
    luot = None
    if now.time() < dtime(9, 0):
        try:
            luot = thu_so_nhe()
        except Exception as e:  # noqa: BLE001
            ghi_nhat_ky("thu số gọn lỗi", loi=str(e)[:200])
    if now.time() >= dtime(*GIO_BAO_SANG) and (luot or now.time() >= dtime(8, 0)):
        try:
            bao_sang()
        except Exception as e:  # noqa: BLE001
            ghi_nhat_ky("báo cáo sáng lỗi", loi=str(e)[:300])


def thu_so(so_ngay: int = 7) -> str:
    """Anh chốt 15/12: cập nhật số liệu 1 lần/TUẦN (sáng thứ Hai) – cũng giữ tần suất thấp theo điều khoản Facebook 3.2.3.
    Bỏ qua nếu đã có lượt trong `so_ngay` ngày; chỉ chạy khi Studio rảnh; rồi chạy chuỗi phân tích. Trả thư mục lượt."""
    cu = luot_moi_nhat()
    if cu and datetime.strptime(cu.name[:8], "%Y%m%d") > bay_gio() - timedelta(days=so_ngay):
        return str(cu)
    if hang_cho():
        ghi_nhat_ky("bỏ thu số – Studio đang bận")
        return ""
    tt = ROOT / "tools"
    r = subprocess.run([str(PY), "-I", "-X", "utf8", str(tt / "thu_thap_fb.py"), "thu-thap"], capture_output=True, creationflags=AN,
                       text=True, encoding="utf-8", cwd=str(ROOT), timeout=3600)
    m = re.search(r"Lưu ở: (.+)", r.stdout)
    ghi_nhat_ky("thu số", ok=r.returncode == 0, thu_muc=m.group(1).strip() if m else "", duoi=r.stdout[-300:])
    if not m:
        return ""
    luot = m.group(1).strip()
    for cmd in (["lich_su_dang.py"], ["doc_insights.py", luot], ["phan_tich.py", luot], ["kho_hook.py", luot]):
        rr = subprocess.run([str(PY), "-I", "-X", "utf8", str(tt / cmd[0]), *cmd[1:]], capture_output=True, text=True,
                            encoding="utf-8", cwd=str(ROOT), timeout=900, creationflags=AN)
        ghi_nhat_ky("phân tích", buoc=cmd[0], ok=rr.returncode == 0, duoi=(rr.stdout + rr.stderr)[-200:])
    return luot


# ------------------------------------------------------------------ thứ Hai: số liệu tuần + báo cáo + hướng đi tuần tới
CHO_THU_SO = NHAT_KY / ".cho-thu-so"     # có file này: không gửi việc mới cho Studio (đợi Studio rảnh để thu số)
HUONG_TUAN = ROOT / "tu-chay" / "huong-di-tuan.md"


def lam_tuan():
    """Anh chốt 15/12: không cần báo mỗi ngày – sáng thứ Hai cập nhật tất cả: thống kê số liệu fanpage + hướng đi tuần tới.
    1) ngừng gửi việc mới, đợi Studio làm xong hàng chờ (tối đa 100 phút) – công cụ thu số dùng chung Cốc Cốc với Studio
    2) thu số Business Suite 6 page + chuỗi phân tích  3) Claude viết báo cáo tuần (file 02 mục 7) + hướng đi cho bộ ra lệnh
    4) ra lệnh + duyệt như thường (lượt 05:30/06:00 có thể bị khoá vì lượt này đang chạy)."""
    if not bat_studio():
        return
    luot = ""
    CHO_THU_SO.write_text(bay_gio().isoformat(timespec="seconds"), encoding="utf-8")
    try:
        het = bay_gio() + timedelta(minutes=100)
        while hang_cho() and bay_gio() < het:
            time.sleep(60)
        luot = thu_so(so_ngay=5) if not hang_cho() else ""
        if not luot:
            ghi_nhat_ky("tuần: chưa thu được số mới (Studio bận) – báo cáo dùng lượt cũ", luot_cu=str(luot_moi_nhat() or ""))
    finally:
        CHO_THU_SO.unlink(missing_ok=True)
    gui_bu(False)                           # cho Studio làm tiếp ngay
    ngay = bay_gio().strftime("%Y-%m-%d")
    lenh_tuan = [str(LENH / f"{(bay_gio() - timedelta(days=i)):%Y-%m-%d}.json") for i in range(1, 8)]
    ngu_canh = {
        "hom_nay": ngay,
        "luot_so_lieu": luot or str(luot_moi_nhat() or ""),
        "thu_so_moi": bool(luot),
        "bao_cao_so_lieu": str(max((ROOT / "bao-cao").glob("so-lieu-*.md"), default="")),
        "bao_cao_tuan_truoc": str(max((ROOT / "bao-cao" / "tuan").glob("*.md"), default="")) if (ROOT / "bao-cao" / "tuan").exists() else "",
        "phieu_lenh_7_ngay": [p for p in lenh_tuan if Path(p).exists()],
        "ket_qua_duyet": "bao-cao/duyet/",
        "nhat_ky": [str(NHAT_KY / f"{(bay_gio() - timedelta(days=i)):%Y-%m-%d}.jsonl") for i in range(1, 8)],
        "bao_cao_tu_studio": doc_tu_studio(60),
        "gop_y_anh": gop_y_anh_gan_day(200),
        "huong_di_tuan_truoc": str(HUONG_TUAN) if HUONG_TUAN.exists() else "",
        "trang": {k: {"name": p["name"], "skill": p["skill"], "gio": p["gio"]} for k, p in PAGES.items()},
    }
    prompt = (ROOT / "tu-chay" / "bao-cao-tuan.md").read_text(encoding="utf-8") + \
        "\n\n## Ngữ cảnh (JSON)\n```json\n" + json.dumps(ngu_canh, ensure_ascii=False, indent=1) + "\n```\n"
    txt = hoi_claude(prompt, timeout=3000, tho=True, max_turns=100, web=True).strip()
    txt = re.sub(r"^```(?:markdown|md)?\s*|\s*```$", "", txt)
    out = ROOT / "bao-cao" / "tuan" / f"{ngay}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(txt + "\n", encoding="utf-8")
    m = re.search(r"^## 6\..*?(?=^## 7\.|\Z)", txt, re.M | re.S)    # mục 6 = hướng đi cho bộ ra lệnh cả tuần
    if m:
        HUONG_TUAN.write_text(f"<!-- Tạo tự động từ bao-cao/tuan/{ngay}.md – dùng cho mọi lượt ra lệnh tới thứ Hai sau -->\n"
                              + m.group(0).strip() + "\n", encoding="utf-8")
    m7 = re.search(r"^## 7\..*", txt, re.M | re.S)       # mục 7 = điều học được từ bên ngoài -> sổ kiến thức
    if m7:
        so = ROOT / "kien-thuc" / "11-hoc-hang-tuan.md"
        cu = so.read_text(encoding="utf-8") if so.exists() else (
            "# Học hằng tuần (tự động, sáng thứ Hai)\n\n*Mỗi tuần một mục, mới nhất ở trên. Là nguồn ngoài, độ tin cậy ghi từng ý. "
            "Luật Meta mới thì kiểm lại rồi mới sửa file 01.*\n")
        dau, _, sau = cu.partition("\n## ")
        so.write_text(dau.rstrip() + f"\n\n## Tuần {ngay}\n" + re.sub(r"^## 7\.[^\n]*\n", "", m7.group(0)).strip() + "\n"
                      + (("\n## " + sau) if sau else ""), encoding="utf-8")
    ghi_nhat_ky("báo cáo tuần", file=str(out), co_huong_di=bool(m), thu_so_moi=bool(luot))
    lam_sang(khong_thu_so=True, thu=False)
    lam_duyet(False)


# ------------------------------------------------------------------ duyệt + hẹn giờ đăng
def tai_lieu_duyet(run_dir: Path, job: dict) -> dict:
    soat = run_dir / "_soat"
    return {
        "run": run_dir.name,
        "content_sheet": str(soat / "content-sheet.jpg") if (soat / "content-sheet.jpg").exists() else "",
        "anh_tung_canh": [str(p) for p in sorted(soat.glob("canh*.jpg"))],
        "thumbnail": str(next(iter(sorted(run_dir.glob("*-thumbnail.jpg"))), "")),
        "caption": str(next(iter(sorted(run_dir.glob("*-content-facebook.txt"))), "")),
        "kich_ban": str(STUDIO / job["plan"]) if job.get("plan") else "",
        "log_studio": job.get("log", [])[-12:],
    }


def thay_caption(run_dir: Path, kq: dict, d: dict) -> None:
    """Video do em ra lệnh: thay caption Studio bằng bản em viết lại (giữ bản gốc ở _ban-goc/). Bản mới không hợp lệ thì giữ gốc."""
    moi = (d.get("caption_anh") or kq.get("caption_moi") or "").strip()    # anh sửa caption trong app thì dùng bản của anh
    fs = sorted(run_dir.glob("*-content-facebook.txt"))
    if not moi or not fs or d.get("da_thay_caption"):
        return
    so_tag = len(re.findall(r"#\w+", moi))
    if len(moi) < 80 or len(moi) > 2200 or so_tag > 5 or re.search(r"https?://|www\.", moi) or "xem đến hết" in moi.lower():
        ghi_nhat_ky("giữ caption gốc – bản mới không hợp lệ", ma=d["ma_lenh"], so_tag=so_tag, dai=len(moi))
        return
    goc = run_dir / "_ban-goc"
    goc.mkdir(exist_ok=True)
    (goc / (fs[0].name + ".goc.txt")).write_text(fs[0].read_text(encoding="utf-8"), encoding="utf-8")
    fs[0].write_text(moi + "\n", encoding="utf-8")
    d["da_thay_caption"] = True
    ghi_nhat_ky("thay caption", ma=d["ma_lenh"], run=run_dir.name, dong_dau=moi.splitlines()[0][:120])


def gui_bu(thu: bool, toi_da: int = HANG_CHO_TOI_DA):
    """Gửi các phiếu chờ theo thứ tự GIỜ ĐĂNG (sớm trước) cho tới khi hàng chờ Studio đủ `toi_da`.
    Phiếu không còn kịp (thời gian làm theo skill + hàng chờ > giờ khe + TRE_TOI_DA) thì bỏ."""
    if dang_dung():
        return
    if giu_hang():
        ghi_nhat_ky("GIỮ HÀNG – ưu tiên video tối nay, chưa gửi phiếu ngày sau")
        return
    tam_dung = studio_tam_dung() or ("đang đợi Studio rảnh để thu số thứ Hai" if CHO_THU_SO.exists() else "")
    if tam_dung:
        ghi_nhat_ky("Studio đang TẠM DỪNG – chưa gửi phiếu chờ", ly_do=tam_dung[:200])
        if studio_tam_dung():
            bao_loi("studio-tam-dung", f"Studio TẠM DỪNG hàng chờ: {tam_dung[:250]}. Video mới KHÔNG được tạo cho tới khi hết lỗi "
                    "(nếu là hết credit Flow thì anh nạp thêm giúp em; xong em tự chạy tiếp).", 2)
        return
    files = moi_lenh(3)
    cho = sorted(((f, d) for f, ds in files for d in ds if d.get("trang_thai") == "cho-gui"),
                 key=lambda x: x[1].get("gio_dang", ""))
    doi = set()
    for f, d in cho:
        q = hang_cho()
        if q >= toi_da:
            break
        can_phut = PHUT_LAM[PAGES[d["page"]]["skill"]] + q * 35 + 30   # làm + chờ các việc trước + duyệt/hẹn giờ
        # phiếu làm lại (nhất là anh yêu cầu sửa) không bỏ vì lỡ giờ: làm xong em xếp sang giờ trống kế tiếp của page
        if not d.get("lam_lai") and \
                datetime.fromisoformat(d["gio_dang"]) + timedelta(minutes=TRE_TOI_DA) - bay_gio() < timedelta(minutes=can_phut):
            d.update(trang_thai="bo", ly_do_bo=f"không còn kịp giờ đăng (cần ~{can_phut} phút)")
            bao_loi(f"khong-kip-{d['ma_lenh']}", f"Video {ten_page(d['page'])} {d['gio_dang'][5:16].replace('T', ' ')} KHÔNG CÒN KỊP làm "
                    f"(Studio còn {q} việc trong hàng chờ). Khe này có thể thiếu video.", 24)
        else:
            # phiếu làm lại: đã kiểm trùng lần đầu; kiem_trung.py sẽ thấy chính video hỏng của nó nên bỏ qua
            trung, chi_tiet = (False, "") if d.get("lam_lai") else kiem_trung(d["chu_de"])
            if trung:
                d.update(trang_thai="trung", ly_do_bo=chi_tiet[:600])
            else:
                gui_lenh(d, thu)
        ghi_nhat_ky("gửi phiếu chờ", ma=d["ma_lenh"], gio=d.get("gio_dang"), trang_thai=d["trang_thai"],
                    ly_do=d.get("ly_do_bo", "")[:150])
        doi.add(f)
    for f, ds in files:
        if f in doi and not thu:          # chạy thử: không ghi đè phiếu thật
            ghi_json(f, ds)


def lam_duyet(thu: bool):
    if not cong_mo() and not bat_studio():
        return
    sang_nho(thu)          # báo cáo sáng (việc nhỏ mỗi ngày) – thu số gọn TRƯỚC khi gửi việc mới cho Studio
    gui_bu(thu)
    if not thu:
        cham_song_song(thu)   # mọi lần hỏi Claude đang chờ chạy cùng lúc (anh: "đồng thời mọi việc thì mới nhanh được")
    qd = doc_json(QUYET_DINH, {}) or {}
    moi_cho_anh: list[dict] = []
    flow_q = hang_flow()        # việc đã chốt đang chờ/đang tạo trên Flow – giữ ≤ FLOW_TOI_DA, giờ đăng sớm trước
    for f, ds in moi_lenh(3):
        doi = False
        for d in sorted(ds, key=lambda x: str(x.get("gio_dang", ""))):
            q = qd.get(d.get("ma_lenh", ""))      # quyết định anh bấm trong app Quản lý Fanpage
            if q and not d.get("anh_quyet_luc") and q.get("luc") != d.get("anh_sua_luc") \
                    and d.get("trang_thai") in DUOC_QUYET:
                ghi_gop_y_anh(d, q)
                if q.get("hanh_dong") == "duyet":
                    d.update(trang_thai="dat-cho-dang", anh_quyet_luc=q.get("luc"), caption_anh=(q.get("caption") or "").strip())
                elif q.get("hanh_dong") == "bo":
                    d.update(trang_thai="anh-bo", anh_quyet_luc=q.get("luc"), ly_do_bo=q.get("ghi_chu") or "anh bỏ trong app")
                elif q.get("hanh_dong") == "sua":            # anh: "em cần điều chỉnh lại những thứ anh feedback"
                    sua_theo_anh(d, q)
                ghi_nhat_ky("anh quyết định", ma=d["ma_lenh"], hanh_dong=q.get("hanh_dong"), trang_thai=d["trang_thai"],
                            ghi_chu=(q.get("ghi_chu") or "")[:200])
                doi = True
            if d.get("trang_thai") == "cho-anh-duyet" and tu_dang(d) and not d.get("studio_dang"):
                d["trang_thai"] = "dat-cho-dang"    # anh 16/12 ~09:15: "giờ không cần anh duyệt, em hãy tự động làm hết"
                ghi_nhat_ky("tự đăng (anh cho phép, không cần duyệt)", ma=d["ma_lenh"], gio=d.get("gio_dang"))
                doi = True
            if d.get("trang_thai") == "viet-kb" and giu_hang() and not d.get("gio_dang", "").startswith(bay_gio().strftime("%Y-%m-%d")):
                continue                                    # giữ hàng: chưa chốt/duyệt kịch bản ngày sau (chưa cho lên Flow)
            if d.get("trang_thai") == "viet-kb":           # chốt kịch bản TRƯỚC khi tạo video (tối đa 2 lần)
                job = viec_studio(d["job_id"])
                if job.get("status") == "error":
                    d.update(trang_thai="loi", ly_do_bo=(job.get("error") or "")[:300])
                    ghi_nhat_ky("Studio lỗi khi viết kịch bản", ma=d["ma_lenh"], loi=d["ly_do_bo"])
                    doi = True
                    continue
                if job.get("status") != "review" or not job.get("plan"):
                    continue                                  # Studio còn đang viết
                if dang_dung():
                    continue
                kq = kiem_kich_ban(d, job)
                dat_kb = bool(kq.get("dat")) and int(kq.get("diem_noi_dung") or 0) >= NGUONG_NOI_DUNG \
                    and not kq.get("doi_meo") and not (set(kq.get("co_do") or []) & CO_DO_CHAN)
                if dat_kb and studio_tam_dung():
                    continue
                if dat_kb and flow_q >= FLOW_TOI_DA:
                    continue      # 16/12: Flow làm nối tiếp ~20–28 phút/việc – gửi dồn chỉ làm việc sau xếp hàng lâu; chờ bớt rồi gửi
                if dat_kb and not d.get("gio_dang", "").startswith(bay_gio().strftime("%Y-%m-%d")) and hom_nay_chua_xong():
                    continue      # anh 16/12: xong nội dung HÔM NAY rồi mới cho việc ngày sau lên Flow (kịch bản đã chấm, lưu sẵn)      # kịch bản đã chốt (lưu sẵn) – Flow hết credit/tạm dừng: chưa cho lên Flow, có credit là đi ngay
                d.setdefault("kiem_kb", []).append({"lan": d.get("kb_lan", 1), "dat": dat_kb, "diem_noi_dung": kq.get("diem_noi_dung"),
                                                    "ly_do": (kq.get("ly_do") or "")[:400], "job": d["job_id"]})
                if dat_kb:
                    edits = [e for e in (kq.get("sua_loi_thoai") or []) if isinstance(e, dict) and e.get("id") and e.get("dialogue")] \
                        if PAGES[d["page"]]["skill"] == "giai-phap" else []
                    try:                                  # có sửa lời thì Studio khớp lại hình (có thể lâu)
                        r = api(f"/api/jobs/{d['job_id']}/approve", {"edits": edits}, timeout=900 if edits else 120)
                    except Exception as e:  # noqa: BLE001
                        r = {"error": f"{type(e).__name__}: {e}"}
                    ok = bool((r or {}).get("ok")) or viec_studio(d["job_id"]).get("status") in ("queued", "generating",
                                                                                                "merging", "done")
                    flow_q += 1 if ok else 0
                    d.update(trang_thai="dang-lam" if ok else "loi", **({} if ok else {"ly_do_bo": f"duyệt kịch bản lỗi: {r}"[:300]}))
                    ghi_nhat_ky("chốt kịch bản – cho tạo video", ma=d["ma_lenh"], lan=d.get("kb_lan"), ok=ok,
                                diem_noi_dung=kq.get("diem_noi_dung"), sua_loi=len(edits))
                elif int(d.get("kb_lan") or 1) < 2 and not (set(kq.get("co_do") or []) & {"thu_y", "chua_benh"}):
                    d["gop_y_kb"] = (kq.get("gop_y_viet_lai") or "; ".join(kq.get("loi") or []))[:1500]
                    gui_lenh(d, thu)                          # lần 2: Studio viết lại theo góp ý (vẫn chưa tốn credit)
                    ghi_nhat_ky("kịch bản chưa đạt – nhờ Studio viết lại (lần 2)", ma=d["ma_lenh"], gop_y=d["gop_y_kb"][:200])
                else:
                    d.update(trang_thai="khong-dat-kb", ly_do_bo=f"kịch bản không đạt sau {d.get('kb_lan')} lần kiểm: "
                             + (kq.get("ly_do") or "")[:250])
                    ghi_nhat_ky("bỏ – kịch bản không đạt (chưa tốn credit Flow)", ma=d["ma_lenh"], ly_do=d["ly_do_bo"][:200])
                doi = True
                continue
            if d.get("trang_thai") in ("cho-studio-dang", "da-hen") and d.get("run_dir"):
                doi = theo_doi_dang(d) or doi
                continue
            if d.get("trang_thai") not in ("dang-lam", "cho-duyet", "dat-cho-dang"):
                continue
            job = viec_studio(d["job_id"])
            if d["trang_thai"] == "dang-lam":
                if job.get("status") == "error" and "tắt giữa chừng" in (job.get("error") or "") and \
                        bay_gio().timestamp() - float(job.get("updated") or job.get("finished") or 0) < 3600:
                    continue      # lỗi tạm do Studio khởi động lại – Studio tự cho chạy lại; chưa coi là lỗi (15/12 20:10)
                if job.get("status") == "error" and d.get("cho_studio_cuu") and \
                        bay_gio().timestamp() - float(d.get("cho_studio_cuu_luc") or 0) < 3 * 3600:
                    continue      # 16/12: phiên Studio đang cứu cảnh đã tạo trên Flow (giao diện chat mới) – chờ, không lập phiếu thay
                if job.get("status") == "error":
                    d.update(trang_thai="loi", ly_do_bo=(job.get("error") or "")[:300])
                    ghi_nhat_ky("Studio lỗi", ma=d["ma_lenh"], loi=d["ly_do_bo"])
                    bao_loi(f"studio-loi-{d['ma_lenh']}", f"Studio LỖI khi tạo video {ten_page(d['page'])} "
                            f"{d['gio_dang'][5:16].replace('T', ' ')}: {d['ly_do_bo'][:200]}. Em sẽ lập phiếu thay nếu còn kịp.", 24)
                    doi = True
                    continue
                if job.get("status") != "done" or not job.get("run_dir"):
                    continue
                d.update(trang_thai="cho-duyet", run_dir=job["run_dir"])
                doi = True
            run_dir = STUDIO / d["run_dir"]
            if d["trang_thai"] == "cho-duyet":
                kq = cham_video(d, job)
                diem_video = int(((kq.get("diem_phan") or {}).get("video")) or 0)
                diem_nd = int(((kq.get("diem_phan") or {}).get("noi_dung")) or 0)   # thiếu điểm nội dung = không đăng
                dat = bool(kq.get("dat")) and int(kq.get("diem") or 0) >= NGUONG_DIEM and diem_video >= NGUONG_VIDEO \
                    and diem_nd >= NGUONG_NOI_DUNG and not (set(kq.get("co_do") or []) & CO_DO_CHAN)
                d.update(diem=kq.get("diem"), diem_noi_dung=diem_nd, co_do=kq.get("co_do") or [],
                         trang_thai=("dat-cho-dang" if tu_dang(d) else "cho-anh-duyet") if dat
                         else ("cho-anh" if kq.get("co_do") else "khong-dat"))
                if not dat and co_the_lam_lai(d, kq):
                    lam_lai(d, kq)
                elif not dat and not d.get("studio_dang") and d.get("run_dir_cu") and not (set(kq.get("co_do") or []) & CO_DO_CHAN):
                    chon_ban_tot(d, kq)       # anh 15/12: tạo 2 lần vẫn lỗi thì dừng, chọn 1 trong 2 bản phù hợp hơn
                if d.get("studio_dang"):          # Studio đã/đang tự đăng theo lệnh anh – điểm chỉ để rút kinh nghiệm
                    d["trang_thai"] = "cho-studio-dang"
                if d["trang_thai"] in DUOC_QUYET and not thu:
                    moi_cho_anh.append(d)
                ghi_nhat_ky("duyệt", ma=d["ma_lenh"], run=run_dir.name, diem=kq.get("diem"), dat=dat,
                            co_do=kq.get("co_do"), ly_do=(kq.get("ly_do") or "")[:300])
                doi = True
            if d["trang_thai"] == "dat-cho-dang" and d.get("studio_dang"):
                d["trang_thai"] = "cho-studio-dang"      # anh bảo Studio tự đăng video này (15/12 20:15) – em không đăng
                doi = True
                continue
            if d["trang_thai"] == "dat-cho-dang":
                if dang_dung():
                    ghi_nhat_ky("DỪNG – không đăng", ma=d["ma_lenh"])
                    continue
                gio = datetime.fromisoformat(d["gio_dang"])
                st0 = doc_json(run_dir / "_facebook.json", {}) or {}
                chua_hen = not (st0.get("posted") or st0.get("status") in ("pending", "posting", "scheduled"))
                if gio < bay_gio() + timedelta(minutes=25) or (chua_hen and (trung_khe_page(d) or buoi_bi_chiem(d))):
                    # lỡ giờ -> đăng trễ (≤ TRE_TOI_DA) hoặc giờ trống kế tiếp; khe đã có phiếu thay -> giờ trống kế tiếp
                    tre = gio_tre(d) if not trung_khe_page(d) else None
                    if tre:
                        moi = tre.isoformat(timespec="minutes")
                    else:
                        khe = [k for k in khe_trong(bay_gio() + timedelta(minutes=30), bay_gio() + timedelta(days=2))
                               if k["page"] == d["page"]]
                        if not khe:
                            continue
                        moi = khe[0]["gio_dang"]
                    ghi_nhat_ky("đổi giờ đăng (video xong muộn)", ma=d["ma_lenh"], tu=d["gio_dang"], sang=moi)
                    d["gio_dang"] = moi
                    gio = datetime.fromisoformat(d["gio_dang"])
                st = doc_json(run_dir / "_facebook.json", {}) or {}
                if st.get("posted") or st.get("status") in ("pending", "posting", "scheduled"):
                    d["trang_thai"] = "da-hen" if (st.get("posted") or st.get("status") == "scheduled") else "cho-studio-dang"
                    doi = True
                    continue
                if thu:
                    ghi_nhat_ky("THỬ – sẽ hẹn đăng", ma=d["ma_lenh"], gio=d["gio_dang"])
                    continue
                thay_caption(run_dir, doc_json(DUYET / f"{run_dir.name}.json", {}) or {}, d)
                r = api("/api/facebook", {"run": run_dir.name, "pages": [PAGES[d["page"]]["aid"]], "mode": "fb-schedule",
                                          "at": gio.strftime("%Y-%m-%dT%H:%M")})
                ok = bool((r or {}).get("ok"))
                d["trang_thai"] = "cho-studio-dang" if ok else "loi-dang"   # Studio mới NHẬN lệnh – chưa lên Facebook
                if not ok:
                    bao_loi(f"loi-dang-{d['ma_lenh']}", f"HẸN ĐĂNG LỖI: video {ten_page(d['page'])} {d['gio_dang'][5:16].replace('T', ' ')} "
                            f"– Studio trả về: {str(r)[:200]}. Video đã làm xong nhưng chưa lên lịch Facebook.", 24)
                d["ket_qua_dang"] = r
                ghi_nhat_ky("hẹn đăng", ma=d["ma_lenh"], run=run_dir.name, page=d["page"], gio=d["gio_dang"], ok=ok,
                            tra_ve=str(r)[:200])
                doi = True
        if doi:
            ghi_json(f, ds)
    if moi_cho_anh:
        bao_anh(moi_cho_anh)
    lap_khe(thu)
    if not thu:
        kiem_dang_deu()


def den_lap(tu: datetime) -> datetime:
    """LÀM TRƯỚC 1 NGÀY (anh đồng ý 15/12 ~17:45): luôn lập phiếu tới HẾT NGÀY MAI (ít nhất 24 giờ). Studio làm trước
    theo sức, anh duyệt buổi tối, em hẹn giờ sẵn trên Facebook – máy tắt/mất điện hôm sau thì Facebook vẫn tự đăng."""
    het_mai = datetime.combine(bay_gio().date() + timedelta(days=1), dtime(23, 59))
    return max(tu + timedelta(hours=24), het_mai)


GIU_HANG = ROOT / "nhat-ky" / ".giu-hang"


def hom_nay_chua_xong() -> list[str]:
    """Anh 16/12 ~09:20: "em cần đảm bảo nội dung hôm nay đã rồi mới làm đến ngày tiếp theo".
    Còn phiếu nào của HÔM NAY (giờ đăng chưa quá 3 tiếng) đang chờ chốt/tạo/chấm thì chưa cho việc ngày sau lên Flow."""
    hom_nay = bay_gio().strftime("%Y-%m-%d")
    moc = (bay_gio() - timedelta(hours=3)).isoformat(timespec="minutes")
    con = []
    for _, ds in moi_lenh(3):
        for d in ds:
            g = str(d.get("gio_dang", ""))
            if g[:10] == hom_nay and g >= moc and d.get("trang_thai") in ("viet-kb", "dang-lam", "cho-duyet", "cho"):
                con.append(d.get("ma_lenh", ""))
    return con


def giu_hang() -> bool:
    """Anh 15/12 19:10 "phải đủ hết 6 video mỗi video 1 kênh": khi phải làm gấp video bù cho tối nay, tạm KHÔNG đưa việc
    ngày sau lên Flow (không gửi phiếu, không duyệt kịch bản, không lấp khe) tới giờ hết hạn ghi trong file."""
    if not GIU_HANG.exists():
        return False
    try:
        het = datetime.fromisoformat(GIU_HANG.read_text(encoding="utf-8").strip())
    except ValueError:
        het = bay_gio()
    if bay_gio() >= het:
        GIU_HANG.unlink(missing_ok=True)
        return False
    return True


def lap_khe(thu: bool) -> None:
    """Anh 15/12: "luôn phải đủ 3 video 1 ngày mỗi page, sáng - trưa - tối". Mỗi giờ (lượt duyệt 15 phút gọi vào) xem
    24 giờ tới còn khe nào trống – do phiếu hỏng kịch bản, video trượt, trùng, lỡ giờ, anh bỏ – thì lập phiếu thay ngay,
    không đợi 05:30. Không có khe trống thì không tốn gì (không gọi Claude)."""
    if dang_dung() or studio_tam_dung() or CHO_THU_SO.exists() or giu_hang():
        return
    moc = NHAT_KY / ".lap-khe"
    if moc.exists() and bay_gio().timestamp() - moc.stat().st_mtime < 55 * 60:
        return
    moc.write_text(bay_gio().isoformat(timespec="seconds"), encoding="utf-8")
    tu = bay_gio() + max(timedelta(hours=2), timedelta(minutes=hang_cho() * 35 + 95))
    trong = khe_trong(tu, den_lap(tu), page_chay(thu))
    if not trong:
        return
    ghi_nhat_ky("lấp khe trống (giữ đủ 3 video/ngày mỗi page)", so_khe=len(trong),
                khe=[f"{k['page']} {k['gio_dang'][5:]}" for k in trong[:12]])
    lam_sang(khong_thu_so=True, thu=thu)


def trung_khe_page(d: dict) -> bool:
    """Phiếu khác (sống) hoặc bài đã hẹn của CÙNG page nằm trong 40 phút quanh giờ của phiếu này? (anh duyệt muộn một
    video mà khe đã được lấp bằng phiếu thay) -> phải dời giờ, không đăng chồng."""
    ts = datetime.fromisoformat(d["gio_dang"]).timestamp()
    return any(abs(x - ts) < 40 * 60 for x in lich_ca_he(bo_ma=d.get("ma_lenh", "")).get(PAGES[d["page"]]["aid"], []))


def bao_anh(ds: list[dict]) -> None:
    """Anh 15/12: "khi nào xong thì báo anh". Hiện thông báo Windows khi có video mới chờ anh duyệt trong app."""
    ten = {k: p["name"].replace("Thu Thảo – ", "") for k, p in PAGES.items()}
    dat = [d for d in ds if d["trang_thai"] == "cho-anh-duyet"]
    hai = [d for d in ds if d["trang_thai"] == "chon-1-trong-2"]
    noi = f"{len(dat)} video em chấm ĐẠT" if dat else ""
    if hai:
        noi += (" · " if noi else "") + f"{len(hai)} video đã làm 2 lần – em chọn bản tốt hơn"
        dat += hai
    if len(ds) > len(dat):
        noi += (" · " if noi else "") + f"{len(ds) - len(dat)} video chưa đạt (anh quyết)"
    noi += ": " + "; ".join(f"{ten.get(d['page'], d['page'])} {d.get('gio_dang', '')[11:16]}" for d in ds[:4])
    bao_anh_chu("Quản lý Fanpage – có video chờ anh duyệt", noi)


def bao_anh_chu(tieu_de: str, noi: str) -> None:
    try:
        subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "tools" / "bao_anh.ps1"),
                        "-TieuDe", tieu_de, "-NoiDung", noi[:250]], creationflags=AN, timeout=60, capture_output=True)
        ghi_nhat_ky("báo anh (thông báo Windows)", tieu_de=tieu_de, noi_dung=noi[:250])
    except Exception as e:  # noqa: BLE001 – thông báo hỏng không được làm hỏng vòng duyệt
        ghi_nhat_ky("báo anh lỗi", loi=str(e)[:200])


TELEGRAM_DA_BAO = ROOT / "nhat-ky" / ".telegram-da-bao.json"


def bao_loi(khoa: str, noi: str, lap_lai_sau_gio: float = 3) -> None:
    """Anh 15/12: "phải luôn đảm bảo cho anh video được đăng đều, nếu bị lỗi ở khoản nào thì em sẽ báo với anh qua bot
    telegram". Cùng một lỗi (khoa) chỉ báo lại sau `lap_lai_sau_gio` giờ. Hỏng Telegram không được làm hỏng việc chính.
    Tin chỉ có page, giờ, trạng thái, lý do – không token, không dữ liệu khách."""
    da = doc_json(TELEGRAM_DA_BAO, {}) or {}
    now = bay_gio().timestamp()
    if now - float(da.get(khoa) or 0) < lap_lai_sau_gio * 3600:
        return
    try:
        sys.path.insert(0, str(ROOT / "tools"))
        import telegram_bao  # noqa: PLC0415
        ok = telegram_bao.gui(f"⚠ Quản lý Fanpage · {bay_gio():%d/%m %H:%M}\n{noi}")
    except Exception as e:  # noqa: BLE001
        ok = False
        ghi_nhat_ky("Telegram lỗi", loi=str(e)[:200])
    ghi_nhat_ky("báo lỗi Telegram", khoa=khoa, ok=ok, noi_dung=noi[:300])
    if ok:
        da = {k: v for k, v in da.items() if now - float(v) < 7 * 86400}
        da[khoa] = now
        ghi_json(TELEGRAM_DA_BAO, da)
    else:                                   # chưa gửi được (anh chưa nhắn bot) -> ít nhất hiện thông báo Windows
        bao_anh_chu("Quản lý Fanpage – LỖI", noi)


def theo_doi_dang(d: dict) -> bool:
    """15/12 19:53: "đã hẹn" của em trước đây chỉ là Studio NHẬN lệnh; lệnh đăng có thể kẹt (Studio chỉ đăng khi Flow rảnh).
    Theo dõi _facebook.json tới khi Facebook nhận thật: posted / scheduled -> da-hen; lỗi -> loi-dang + Telegram;
    còn pending quá giờ đăng 10 phút -> Telegram (1 lần/giờ). Trả True nếu đổi trạng thái."""
    st = doc_json(STUDIO / d["run_dir"] / "_facebook.json", {}) or {}
    cu = d["trang_thai"]
    if st.get("posted") or st.get("status") == "scheduled":
        d["trang_thai"] = "da-hen"
    elif st.get("status") in ("pending", "posting"):
        d["trang_thai"] = "cho-studio-dang"
        fb_at = float(st.get("fb_at") or 0)
        if fb_at and bay_gio().timestamp() > fb_at + 600:
            bao_loi(f"ket-dang-{d['ma_lenh']}", f"Video {ten_page(d['page'])} hẹn {datetime.fromtimestamp(fb_at):%H:%M} CHƯA LÊN FACEBOOK – "
                    "Studio đang giữ lệnh đăng vì Flow còn bận tạo video (đã báo phiên Studio sửa: ưu tiên đăng trước). "
                    "Flow rảnh là Studio đăng ngay.", 1)
    elif st.get("status") == "error" or st.get("error"):
        d["trang_thai"] = "loi-dang"
        bao_loi(f"loi-dang-{d['ma_lenh']}", f"ĐĂNG LỖI: video {ten_page(d['page'])} – {str(st.get('error'))[:200]}", 24)
    if d["trang_thai"] != cu:
        ghi_nhat_ky("trạng thái đăng", ma=d["ma_lenh"], tu=cu, sang=d["trang_thai"], fb=st.get("status"))
        return True
    return False


def tin_hieu_song() -> None:
    """Tín hiệu "máy còn sống" (anh đồng ý 15/12 ~17:45): mỗi lượt duyệt 15 phút gửi 1 lần ping tới dịch vụ canh ngoài
    (healthchecks.io). Máy tắt/mất mạng -> không có ping -> dịch vụ đó tự nhắn Telegram cho anh. Chỉ gửi 1 yêu cầu GET
    trống tới địa chỉ ping riêng (bi-mat/healthchecks.json) – không kèm dữ liệu nào. Chưa có địa chỉ thì bỏ qua."""
    ch = doc_json(ROOT / "bi-mat" / "healthchecks.json", {}) or {}
    url = str(ch.get("ping_url") or "")
    if not url.startswith("https://hc-ping.com/"):
        return
    try:
        urllib.request.urlopen(url, timeout=10).read()
    except Exception as e:  # noqa: BLE001 – mất mạng thì dịch vụ canh tự báo, không cần làm gì thêm
        ghi_nhat_ky("ping còn sống lỗi", loi=str(e)[:150])


def ten_page(k: str) -> str:
    return PAGES.get(k, {}).get("name", k).replace("Thu Thảo – ", "").replace("Thu Thảo - ", "")


def kiem_dang_deu() -> None:
    """Gọi mỗi lượt duyệt: những rủi ro làm video KHÔNG lên đều -> báo Telegram.
    1) video chờ anh duyệt mà còn ≤ 60 phút tới giờ đăng; 2) khe 3 giờ tới chưa có video nào đang làm/đã xong."""
    now = bay_gio()
    if dtime(20, 0) <= now.time() < dtime(22, 30):          # làm trước 1 ngày: nhắc anh duyệt buổi tối, 1 lần/ngày
        cho = [d for _, ds in moi_lenh(2) for d in ds
               if d.get("trang_thai") in DUOC_QUYET and not d.get("anh_quyet_luc") and d.get("run_dir")]
        if cho:
            bao_loi(f"nhac-duyet-{now:%Y%m%d}", f"Có {len(cho)} video đang CHỜ ANH DUYỆT (gồm video cho ngày mai). Anh mở app "
                    "Quản lý Fanpage duyệt trong tối nay để em hẹn giờ sẵn – mai máy có tắt thì Facebook vẫn tự đăng.\n"
                    + "\n".join(f"- {ten_page(d['page'])} {d['gio_dang'][5:16].replace('T', ' ')}" for d in
                                sorted(cho, key=lambda x: x["gio_dang"])[:12]), 24)
    for _, ds in moi_lenh(2):
        for d in ds:
            if d.get("trang_thai") in DUOC_QUYET and not d.get("anh_quyet_luc") and d.get("gio_dang"):
                con = (datetime.fromisoformat(d["gio_dang"]) - now).total_seconds() / 60
                if 0 < con <= 60:
                    bao_loi(f"cho-duyet-{d['ma_lenh']}", f"Video {ten_page(d['page'])} {d['gio_dang'][11:16]} đang CHỜ ANH DUYỆT, "
                            f"còn {int(con)} phút tới giờ đăng. Anh mở app Quản lý Fanpage duyệt giúp em, không thì video sẽ "
                            "đăng trễ hoặc dời sang khe sau.", 24)
    da = lich_ca_he()
    for k, p in page_chay().items():
        for g in p["gio"]:
            t = datetime.combine(now.date(), datetime.strptime(g, "%H:%M").time())
            for t_ in (t, t + timedelta(days=1)):
                if now + timedelta(minutes=20) < t_ <= now + timedelta(hours=3) and \
                        not any(abs(x - t_.timestamp()) < 40 * 60 for x in da.get(p["aid"], [])):
                    bao_loi(f"khe-trong-{k}-{t_:%Y%m%d%H%M}", f"Khe {ten_page(k)} {t_:%H:%M %d/%m} CHƯA CÓ VIDEO (phiếu hỏng/bị bỏ "
                            "và không còn kịp làm video thay). Page này sẽ thiếu 1 video – em sẽ bù ở khe sau nếu được.", 24)


def kiem_cuoi_ngay() -> None:
    """21:30: hôm nay page nào đăng chưa đủ 3 video -> báo Telegram (anh: "luôn phải đủ 3 video 1 ngày mỗi page")."""
    hom_nay = bay_gio().strftime("%Y-%m-%d")
    da = lich_da_co(tu_luc=datetime.combine(bay_gio().date(), dtime(0, 0)).timestamp())
    thieu = []
    for k, p in PAGES.items():
        n = sum(1 for x in da.get(p["aid"], []) if datetime.fromtimestamp(x).strftime("%Y-%m-%d") == hom_nay)
        if n < len(p["gio"]):
            thieu.append(f"- {ten_page(k)}: {n}/{len(p['gio'])}")
    if thieu:
        bao_loi(f"thieu-ngay-{hom_nay}", "Hôm nay CHƯA ĐỦ 3 video/page:\n" + "\n".join(thieu) +
                "\nChi tiết trong app (tab Lịch đăng) và báo cáo sáng mai.", 24)


def khop() -> dict:
    """Độ khớp em chấm – anh quyết (anh 15/12: "khi nào anh cảm thấy ok thì em hãy chạy tự động").
    Khớp = anh Duyệt video em cho đạt mà không góp ý/không sửa caption, hoặc anh Bỏ/Sửa video em chấm chưa đạt."""
    ds = gop_y_anh_gan_day(500)
    dong_y = sum(1 for x in ds if (x.get("anh") == "duyet" and x["em_cham"].get("em_cho_dat")
                                   and not x.get("ghi_chu") and not x.get("anh_sua_caption"))
                 or (x.get("anh") in ("bo", "sua") and not x["em_cham"].get("em_cho_dat")))
    return {"tong": len(ds), "dong_y": dong_y}


# ------------------------------------------------------------------ báo cáo ngày
def lam_toi():
    try:
        kiem_cuoi_ngay()
    except Exception as e:  # noqa: BLE001
        ghi_nhat_ky("kiểm cuối ngày lỗi", loi=str(e)[:200])
    hom_nay = bay_gio().strftime("%Y-%m-%d")
    dong = [f"# Báo cáo ngày {bay_gio():%d/%m/%Y} – Agent Quản lý Kênh", "",
            f"*Tạo tự động lúc {bay_gio():%H:%M}. Nút dừng: {'**ĐANG DỪNG**' if dang_dung() else 'không'}.*", "",
            "## Lệnh sản xuất 3 ngày gần nhất", "", "| Mã | Page | Giờ đăng | Chủ đề | Trạng thái | Điểm |", "|---|---|---|---|---|---|"]
    for _, ds in moi_lenh(3):
        for d in ds:
            dong.append(f"| {d.get('ma_lenh')} | {d.get('page')} | {d.get('gio_dang', '')[5:]} | {d.get('chu_de', '')[:60]} "
                        f"| {d.get('trang_thai')} | {d.get('diem', '')} |")
    cho = [d for _, ds in moi_lenh(3) for d in ds if d.get("trang_thai") == "cho-anh"]
    dong += ["", "## Cần anh xem", ""]
    dong += [f"- {d['ma_lenh']} ({d.get('run_dir', '')}): cờ {d.get('co_do')}" for d in cho] or ["- Không có."]
    tu_studio = doc_tu_studio(10)
    dong += ["", "## Phiên Studio báo lại (lenh/tu-studio.md, 10 dòng cuối)", ""] + (tu_studio or ["- Chưa có."])
    nk = NHAT_KY / f"{hom_nay}.jsonl"
    if nk.exists():
        rows = [json.loads(x) for x in nk.read_text(encoding="utf-8").splitlines() if x.strip()]
        chi = sum(r.get("chi_phi_usd") or 0 for r in rows)
        dong += ["", "## Nhật ký hôm nay", "", f"- {len(rows)} việc · chi phí Claude chạy nền ≈ ${chi:.2f}"]
        dong += [f"- {r['luc'][11:16]} {r['viec']}" + (f" · {r.get('ma', '')}" if r.get("ma") else "") for r in rows[-25:]]
    out = ROOT / "bao-cao" / "ngay" / f"{hom_nay}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(dong) + "\n", encoding="utf-8")
    ghi_nhat_ky("báo cáo ngày", file=str(out))


def lam_trang_thai():
    print("Nút DỪNG:", "BẬT (không ra lệnh, không đăng)" if dang_dung() else "tắt")
    print("Studio:", "đang chạy" if cong_mo() else "tắt", "| hàng chờ:", hang_cho() if cong_mo() else "-")
    print("Page:", ", ".join(f"{k} ({p['skill']}, {'BẬT' if p['bat'] else 'tắt – chỉ chạy thử'})" for k, p in PAGES.items()))
    for _, ds in moi_lenh(3):
        for d in ds:
            print(f"  {d.get('ma_lenh')}: {d.get('page')} {d.get('gio_dang')} [{d.get('trang_thai')}] {d.get('chu_de', '')[:50]}")
    print("Giờ trống 27 giờ tới:", [f"{k['page']} {k['gio_dang'][5:]}" for k in
                                     khe_trong(bay_gio() + timedelta(minutes=30), bay_gio() + timedelta(hours=27))])


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sang")
    s.add_argument("--khong-thu-so", action="store_true")
    s.add_argument("--thu", action="store_true")
    s.add_argument("--toi-nay", action="store_true")
    d = sub.add_parser("duyet")
    d.add_argument("--thu", action="store_true")
    sub.add_parser("toi")
    sub.add_parser("tuan")
    b = sub.add_parser("bao-sang")
    b.add_argument("--thu", action="store_true")
    sub.add_parser("trang-thai")
    a = ap.parse_args()
    if a.cmd == "trang-thai":
        lam_trang_thai()
        return 0
    NHAT_KY.mkdir(parents=True, exist_ok=True)
    if a.cmd == "duyet":
        tin_hieu_song()
    if KHOA.exists() and time.time() - KHOA.stat().st_mtime < 4 * 3600:
        print("Đang có lượt khác chạy – bỏ qua.")
        if time.time() - KHOA.stat().st_mtime > 100 * 60 and a.cmd == "duyet":
            bao_loi("ket-khoa", "Bộ điều phối bị KẸT hơn 100 phút (một lượt chạy chưa xong) – việc duyệt/hẹn đăng đang chậm. "
                    "Quá 4 giờ em tự mở khoá; nếu vẫn kẹt em sẽ báo lại.", 3)
        return 0
    KHOA.write_text(str(os.getpid()), encoding="utf-8")
    try:
        if a.cmd == "sang":
            lam_sang(a.khong_thu_so, a.thu, a.toi_nay)
        elif a.cmd == "duyet":
            lam_duyet(a.thu)
        elif a.cmd == "toi":
            lam_toi()
        elif a.cmd == "tuan":
            lam_tuan()
        elif a.cmd == "bao-sang":
            bao_sang(a.thu)
    except Exception as e:  # noqa: BLE001
        ghi_nhat_ky("LỖI", lenh=a.cmd, loi=f"{type(e).__name__}: {e}"[:500])
        bao_loi(f"loi-{a.cmd}-{type(e).__name__}", f"Bộ điều phối LỖI ở bước '{a.cmd}': {type(e).__name__}: {str(e)[:300]}. "
                "Lượt 15 phút sau em tự chạy lại; lỗi lặp lại thì em báo tiếp.", 3)
        return 1
    finally:
        KHOA.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
