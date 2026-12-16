"""Báo lỗi cho anh qua bot Telegram (anh giao 15/12/2026: "nếu bị lỗi ở khoản nào thì em sẽ báo với anh qua bot telegram").

Mã bot nằm ở bi-mat/telegram.json, KHÔNG chép vào CLAUDE.md, bộ nhớ, báo cáo hay log.
- chat_id: lấy tự động từ getUpdates sau khi anh nhắn cho bot 1 tin (bot không tự nhắn trước được).
- Lệnh: python telegram_bao.py tim         -> tìm và lưu chat_id của anh
        python telegram_bao.py gui "<chữ>" -> gửi thử
Chỉ dùng thư viện chuẩn. Tin gửi đi chỉ có tên page, giờ, trạng thái và lý do lỗi; không có dữ liệu khách hay token.
"""
from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAU_HINH = ROOT / "bi-mat" / "telegram.json"


def _doc() -> dict:
    try:
        return json.loads(CAU_HINH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _goi(token: str, phuong_thuc: str, du_lieu: dict | None = None, timeout: int = 20) -> dict:
    url = f"https://api.telegram.org/bot{token}/{phuong_thuc}"
    data = urllib.parse.urlencode(du_lieu).encode("utf-8") if du_lieu else None
    with urllib.request.urlopen(urllib.request.Request(url, data=data), timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def tim_chat() -> str:
    """Lấy chat_id cuộc trò chuyện riêng gần nhất mà ai đó nhắn cho bot; lưu lại. Rỗng nếu chưa ai nhắn."""
    ch = _doc()
    if not ch.get("token"):
        return ""
    kq = _goi(ch["token"], "getUpdates")
    ids = [u["message"]["chat"]["id"] for u in kq.get("result", [])
           if u.get("message", {}).get("chat", {}).get("type") == "private"]
    if not ids:
        return ""
    ch["chat_id"] = str(ids[-1])
    CAU_HINH.write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    return ch["chat_id"]


def gui(chu: str) -> bool:
    ch = _doc()
    if not ch.get("token"):
        return False
    chat = ch.get("chat_id") or tim_chat()
    if not chat:
        return False
    kq = _goi(ch["token"], "sendMessage", {"chat_id": chat, "text": chu[:4000], "disable_web_page_preview": "true"})
    return bool(kq.get("ok"))


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "tim":
        print("chat_id:", tim_chat() or "(chưa có – anh cần nhắn cho bot 1 tin, vd /start)")
    elif len(sys.argv) >= 3 and sys.argv[1] == "gui":
        print("ok" if gui(sys.argv[2]) else "không gửi được (chưa có chat_id hoặc mã bot sai)")
    else:
        print(__doc__)
