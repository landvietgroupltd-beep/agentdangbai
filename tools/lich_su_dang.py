"""Lịch sử đăng bài của hệ Thu Thảo, lấy từ Studio Video (CHỈ ĐỌC): ket-qua/*/_facebook.json (status done).

  py -I -X utf8 tools/lich_su_dang.py   -> du-lieu/lich-su-dang-<ngày>.csv
Cột: page, dang_luc, thu, ma, chu_de, do_dai_giay, dong_dau_caption
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STUDIO = Path(r"D:\Làm video AI\Làm video AI")
THU = ["Hai", "Ba", "Tu", "Nam", "Sau", "Bay", "CN"]


def do_dai(mp4: Path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                             capture_output=True, text=True, timeout=30).stdout.strip()
        return round(float(out), 1)
    except Exception:  # noqa: BLE001
        return None


def main() -> int:
    rows = []
    for f in (STUDIO / "ket-qua").glob("*/_facebook.json"):
        try:
            s = json.loads(f.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            continue
        if s.get("status") != "done" or s.get("dry"):
            continue
        d = f.parent
        m = re.search(r"-([0-9a-f]{4})_\d{8}_\d{4}$", d.name)
        ma = m.group(1) if m else ""
        slug = re.sub(r"^y-tuong-|-[0-9a-f]{4}_\d{8}_\d{4}$", "", d.name)
        vids = sorted(p for p in d.glob("*.mp4") if not p.name.startswith("canh"))
        dur = do_dai(vids[-1]) if vids else None
        cap = ""
        for c in d.glob("*-content-facebook.txt"):
            cap = next((ln.strip() for ln in c.read_text(encoding="utf-8").splitlines() if ln.strip()), "")
        for aid, p in (s.get("posted") or {}).items():
            # bài hẹn giờ: 'at' là lúc Studio gửi lịch, giờ lên thật là fb_scheduled_for (14/12/2026 phát hiện)
            at = p.get("fb_scheduled_for") or s.get("fb_scheduled_for") or p.get("at") or s.get("at")
            if not at:
                continue
            t = datetime.fromtimestamp(at)
            rows.append({"page": p.get("page") or s.get("page"), "dang_luc": t.strftime("%Y-%m-%d %H:%M"),
                         "thu": THU[t.weekday()], "ma": ma, "chu_de": slug, "do_dai_giay": dur,
                         "dong_dau_caption": cap[:160]})
    rows.sort(key=lambda r: (r["dang_luc"], r["page"] or ""))
    out = ROOT / "du-lieu" / f"lich-su-dang-{datetime.now():%Y-%m-%d}.csv"
    with out.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), quoting=csv.QUOTE_ALL)
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} bài -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
