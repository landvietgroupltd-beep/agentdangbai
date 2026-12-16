"""Mở app QUẢN LÝ FANPAGE như một phần mềm: bật máy chủ chạy ngầm (127.0.0.1:8766, không cửa sổ đen) rồi mở cửa sổ app
riêng (Edge/Chrome chế độ ứng dụng – không thanh địa chỉ). Chạy bằng pythonw.exe (lối tắt "Quản lý Fanpage" trên Desktop).
"""
import ctypes
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = 8766
URL = f"http://127.0.0.1:{PORT}/"
LOG = ROOT / "nhat-ky" / "_app"
NO_WINDOW = 0x08000000 | 0x00000008          # CREATE_NO_WINDOW | DETACHED_PROCESS


def port_open() -> bool:
    with socket.socket() as s:
        s.settimeout(0.4)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def message(text: str):
    ctypes.windll.user32.MessageBoxW(None, text, "Quản lý Fanpage", 0x10)


def start_server() -> bool:
    LOG.mkdir(parents=True, exist_ok=True)
    py = Path(sys.executable)
    py = py.with_name("python.exe") if py.name.lower() == "pythonw.exe" else py
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    with open(LOG / "server.out.txt", "a", encoding="utf-8") as out, open(LOG / "server.err.txt", "a", encoding="utf-8") as err:
        subprocess.Popen([str(py), "-I", "-X", "utf8", "-u", str(ROOT / "tools" / "app_quan_ly.py"), "--idle-exit", "3600"],
                         cwd=str(ROOT), stdout=out, stderr=err, stdin=subprocess.DEVNULL, env=env, creationflags=NO_WINDOW)
    for _ in range(60):
        if port_open():
            return True
        time.sleep(0.25)
    return False


def find_browser():
    cands = [
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("ProgramFiles", "")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("ProgramFiles", "")) / "Google/Chrome/Application/chrome.exe",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
    ]
    return next((str(c) for c in cands if c.is_file()), None)


def main():
    if not port_open() and not start_server():
        message("Không bật được app Quản lý Fanpage.\nXem lỗi trong nhat-ky\\_app\\server.err.txt")
        return
    browser = find_browser()
    if not browser:
        os.startfile(URL)
        return
    subprocess.Popen([browser, f"--app={URL}", f"--user-data-dir={ROOT / '.app-quan-ly-window'}", "--window-size=1400,920",
                      "--no-first-run", "--no-default-browser-check", "--disable-features=Translate"],
                     creationflags=NO_WINDOW)


if __name__ == "__main__":
    main()
