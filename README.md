# Rcoller

A single-file Windows builder, controller and client. Build one EXE, run it on a
machine, and get a panel with screen, shell, files, processes, webcam, mic and
keylog. No server, no dependencies on the victim, no config files.

> **Educational project. Use at your own risk.**
> Rcoller is not a commercial RAT. It is a learning tool written to show how a
> remote access tool actually works — sockets, framing, Win32 via `ctypes`, a
> PyInstaller build pipeline, persistence and hooking. If you point it at
> something important, back up first. See [Disclaimer](#disclaimer).

---

## Virustotal:
<img width="1848" height="436" alt="image" src="https://github.com/user-attachments/assets/2a109d71-4ede-48d4-bb88-16e86c20bd2a" />
> This is what Rcoller made in the builder, NOT the builder itself


## Contents

- [How it works](#how-it-works)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [Build options](#build-options)
- [Dualhook mode](#dualhook-mode)
- [Persistence](#persistence)
- [Remote tools](#remote-tools)
- [Wire protocol](#wire-protocol)
- [Files written to the target](#files-written-to-the-target)
- [Cleanup](#cleanup)
- [Troubleshooting](#troubleshooting)
- [Design limits](#design-limits)
- [Disclaimer](#disclaimer)

---

## How it works

Rcoller is one `.py` file containing three things:

| Part | Where | Role |
| --- | --- | --- |
| **Builder + controller** (`App`, `ToolWin`, ...) | outer file | Tkinter UI: configure, compile, listen, drive sessions |
| **Client** (`CLIENT_SRC`) | embedded string | The payload. Gets written into the build dir with the config baked in |
| **Dualhook launcher** (`DUAL_SRC`) | embedded string | Optional wrapper that runs the client and the panel from one EXE |

The client is never imported by the builder — it is a string that gets
`base64`-injected config and handed to PyInstaller. That is why the builder can
compile something that has no Python installed on the far end.

Two build shapes exist:

1. **Plain client** — one EXE that only runs the client half. You open the panel
   on your machine and the client dials you (or is found over LAN broadcast).
2. **Dualhook** — one EXE that runs *both*. Double-click it and you get the
   panel plus a local client child process. Useful when you are working on the
   same box, or when you want a single artifact that can be handed over and
   still be driven from that machine.

## Requirements

**Builder machine**

- Windows, Python 3.9+
- `pyinstaller`
- For webcam builds only: `opencv-python` and `numpy`, importable by the
  builder's own interpreter

```bat
pip install pyinstaller opencv-python numpy
```

**Target machine** — nothing. The EXE is self-contained (PyInstaller onefile,
unpacked to `%TEMP%\rc<random>` at runtime).

Dualhook builds must be started from the `.py` source, not from a frozen
builder, because the controller source is copied out of `__file__` at build time.

## Quick start

1. Run the builder: `python Rcoller.py`
2. **Devices** page is the default. The listen port is in the sidebar — leave it
   or change it and hit **Apply**. The panel listens immediately.
3. **Builder** page: set a file name, tick what you want, hit **Build EXE**.
4. Run the resulting EXE on the target. It appears in the Devices list within a
   few seconds (LAN discovery) or after it dials your `Host`.
5. Right-click a device for the tool menu.

A freshly built client installs itself on first run (copy, Defender exclusion,
persistence) — see [Persistence](#persistence).

## Build options

| Field | Meaning |
| --- | --- |
| **Port** | Listen port. Must match the builder's listen port. |
| **File name** | Output name, no `.exe`. |
| **Host** | Your IP. Empty = LAN UDP discovery only. Dualhook defaults to loopback. |
| **Webhook / Webhook 2** | Discord webhook(s) for keylog exfiltration. Empty = local `keys.txt` only. |
| **Install dir** | `Temp` or `Appdata`. |
| **Elevate (UAC)** | Self-elevate on start via `runas`, and persist the boot entry as highest-integrity. |
| **Keylogger** | Compiles the `WH_KEYBOARD_LL` hook in. |
| **Webcam / Microphone** | Enables the camera and mic paths. |
| **Client debug console** | Shows the client's own console window when launched manually. |
| **Dualhook** | Builds the panel+client wrapper instead of a bare client. |

Keylog capture can be filtered to letters, numbers, specials, Ctrl combos and
control keys. Config is also pushable to a live client from **Settings → Live
config** without rebuilding.

Excluded modules (`unittest`, `pip`, `xmlrpc`, `pandas`, `scipy`, ...) keep the
EXE in the low single-digit MB range; `cv2`/`numpy`/`PIL` are excluded
automatically when the webcam box is unticked.

## Dualhook mode

The dualhook EXE has two personalities selected by argv:

- no flag → elevate, allocate a console, open the panel, spawn a hidden client
  child, and watchdog it
- `--child` → run only the client half, dialing loopback

So after a reboot the persisted entry launches `winupdate.exe --child --boot`:
client only, no console, no panel. When you later double-click the EXE to get
your panel back, the panel starts listening, sees the already-running client via
its mutex, and connects to it instead of spawning a second one.

Closing the panel leaves the client running — the child is spawned detached and
breakaway from the panel's job.

## Persistence

`install()` runs on every client start:

1. copies the EXE to `%TEMP%\RcollerHost\winupdate.exe` (or `%APPDATA%`)
2. adds a Defender exclusion for the folder and file
3. writes `run.vbs` — a three-line WScript wrapper that launches the EXE with
   `SW_HIDE`, so a console build never flashes a window
4. registers it twice:
   - scheduled task `WinHostSvc`, `onlogon`, `/rl highest` (silent elevation)
   - `HKCU\...\CurrentVersion\Run\WinHostSvc` as a fallback if task creation is
     blocked by policy

The two entries race at logon; the loser exits on the client mutex, and a
`--boot` instance waits briefly before elevating so only one UAC prompt can ever
appear. The dualhook persists `--child --boot`; the plain client persists
`--boot`.

Persistence is re-applied on every start, so deleting the task alone does not
stick. Use **Remove persistence** to clear task, Run value and `run.vbs`.

## Remote tools

| Tool | Notes |
| --- | --- |
| **Screen** | Desktop grab via GDI, PNG, ~2 fps, DPI aware, multi-monitor offsets handled. Mouse and keyboard injection are separate toggles, off by default, and need the view focused. |
| **Shell** | `cmd.exe`, no window, 90 s timeout. |
| **Files** | Browse, download, upload, run, mkdir, delete. |
| **Processes** | `tasklist`, kill by PID. |
| **Webcam** | DirectShow/MSMF, index selectable, self-recovering. Needs a cv2 build. |
| **Audio** | 16 kHz mono PCM stream, save as WAV on your side. |
| **Keylog** | Live buffer plus periodic webhook flush. |
| **Clipboard** | Get/set, Unicode first then ANSI. |
| **Message box / Black screen** | Cosmetic, one-shot. |
| **Policy** | Toggle `DisableTaskMgr`, `DisableRegistryTools`, `DisableCMD` for the current user. |

## Wire protocol

Deliberately boring: `[4-byte big-endian length][1-byte ASCII code][payload]`.

| Code | Direction | Payload |
| --- | --- | --- |
| `H` | client → panel | JSON hello (user, host, OS, admin, pid, paths) |
| `J` | both | JSON command / JSON response |
| `S` | client → panel | PNG screen frame |
| `C` | client → panel | PNG camera frame |
| `M` | client → panel | raw PCM |
| `B` / `U` | both | file chunks |

Discovery is a UDP broadcast of `RCOLLER?` to port `port`; any client that sees
it answers `RCOLLER!` from that same socket and the panel dials back.

## Files written to the target

```
%TEMP%\RcollerHost\        (or %APPDATA%\RcollerHost\)
├── winupdate.exe          installed copy
├── run.vbs                hidden launcher
├── keys.txt               pending keylog buffer
└── rcoller.log            client log
```

Plus `WinHostSvc` in the scheduled task list and in `HKCU\...\Run`.

## Cleanup

- **Selfdestruct** — flushes and deletes `keys.txt` and the log, drops the
  Defender exclusion, closes the black-screen window. Stays connected, keeps
  persistence.
- **Full remove** — everything above plus deleting task, Run value, `run.vbs`,
  the folder and the binary itself, then exits. Driven by a detached PowerShell
  process so it can delete its own image.

## Troubleshooting

**Client never shows up** — check the port matches, and that the panel is
actually listening (status bar). Behind a router you need port forwarding, or
use LAN discovery on the same subnet.

**"Webcam is ticked but cv2 can't be imported"** — install `opencv-python` and
`numpy` into the same Python that runs the builder. Not into some other venv.

**SmartScreen / Defender** — the EXE is unsigned and PyInstaller onefile, so
both will complain. That is what the self-added exclusion is for.

**Panel opens behind other windows** — it forces itself to the foreground once
on start; if it still loses, check the console for a Tk self-test failure.

**Build fails** — read the compiler output pane. Usually a missing package or a
locked output file.

**No camera, no frames** — another app owns the device. Close Teams/Zoom, or try
a different index.

## Design limits

- One attacker at a time; no TLS, no auth — the first peer to connect wins.
- No file transfer resume, no compression, no chunking protocol.
- Screen and camera are MJPEG-in-PNG-per-frame; fine over LAN, poor over WAN.
- Keylog is a global low-level hook: it captures everything, including elevated
  windows only if the client itself is elevated.
- No session multiplexing, no reconnect backoff tuning, no IPv6.
- Persistence is per-user (`onlogon` + `HKCU`), not per-machine.
- Written against Windows only. `ctypes`, `winsound`/`winmm`, GDI.

---

## Disclaimer

Rcoller is a hobby/educational project, provided **as is**, without warranty of
any kind, express or implied, including but not limited to fitness for a
particular purpose and non-infringement.

**The author is not responsible or liable for anything that happens as a result
of using Rcoller** — including data loss, corrupted files, missed deadlines,
locked-out users, machines that will not cleanly uninstall, antivirus quarantines,
bricked installs, or any direct, indirect, incidental or consequential damages
arising from its use or misuse.

Rcoller is intended **for educational purposes only**: to be read, modified,
broken and rebuilt in order to learn how remote access tooling works. It is not
audited, not hardened, and not a drop-in replacement for a commercial RAT. Read
the code before trusting it with anything that matters.

If you redistribute Rcoller or a build of it, keep this section intact.

**You are responsible for the machines you run it on.** Get permission before
deploying to someone else's box.
