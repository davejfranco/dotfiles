#!/usr/bin/env python3
"""Update the user-installed Grok Bot AppImage, without root or pacman."""
import argparse
import fcntl
import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import tempfile
import time
from urllib.parse import urlparse

PAGE = "https://cursor.com/download/bot"
HOME = Path.home()
ROOT = HOME / ".local/share/grok-bot"
WRAPPER = HOME / ".local/bin/grok-bot"
DESKTOP = HOME / ".local/share/applications/grok-bot.desktop"
CURRENT = ROOT / "current.AppImage"
STATE = HOME / ".local/state/grok-bot"
VERSION = re.compile(r"/linux/x64/Grok_Bot_(\d+\.\d+\.\d+)\.AppImage$")


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.urls.extend(v for k, v in attrs if k == "href" and v)


def latest_release(html):
    parser = Links()
    parser.feed(html)
    releases = []
    for url in parser.urls:
        parsed = urlparse(url)
        match = VERSION.search(parsed.path)
        if (parsed.scheme == "https" and parsed.netloc == "downloads.cursor.com"
                and parsed.path.startswith("/grokbot/stable/") and match):
            version = match.group(1)
            releases.append((tuple(map(int, version.split("."))), version, url))
    if not releases:
        raise RuntimeError("No official stable Linux x64 AppImage link found; page format may have changed.")
    _, version, url = max(releases)
    return version, url


def installed_version():
    if CURRENT.is_symlink():
        text = os.readlink(CURRENT)
    elif WRAPPER.exists():
        text = WRAPPER.read_text()
    else:
        return None
    match = re.search(r"Grok_Bot_(\d+\.\d+\.\d+)\.AppImage", text)
    return match.group(1) if match else None


def curl(*args):
    return subprocess.run(["curl", "--fail", "--location", "--proto", "=https",
                           "--proto-redir", "=https", "--silent", "--show-error",
                           "--retry", "2", "--connect-timeout", "20", *args],
                          check=True, capture_output=True, text=True)


def grok_processes():
    """Match only main Grok desktop processes, not the unrelated Grok CLI."""
    result = {}
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit():
            continue
        try:
            if proc.stat().st_uid != os.getuid():
                continue
            exe = os.readlink(proc / "exe")
            args = (proc / "cmdline").read_bytes().split(b"\0")
            if any(arg.startswith(b"--type=") for arg in args):
                continue
            appimage = (exe.startswith("/tmp/.mount_Grok_")
                        and Path(exe).name in ("grok-bot", "sand"))
            packaged = exe in ("/opt/Grok Bot/grok-bot", "/opt/Grok Bot/sand")
            if appimage or packaged:
                # Retain identity so a recycled PID is never signalled.
                start = (proc / "stat").read_text().rsplit(")", 1)[1].split()[19]
                result[int(proc.name)] = start
        except (OSError, IndexError):
            continue
    return result


def quit_grok():
    running = grok_processes()
    for pid, identity in running.items():
        if grok_processes().get(pid) == identity:
            print(f"Quitting Grok Bot (PID {pid}) with SIGTERM...", flush=True)
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
    deadline = time.monotonic() + 30
    while grok_processes():
        if time.monotonic() > deadline:
            raise RuntimeError("Grok did not quit within 30 seconds. Quit it manually and retry; no forced kill performed.")
        time.sleep(0.5)


def atomic_text(path, content, mode):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as handle:
            handle.write(content)
        os.chmod(name, mode)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def integrate():
    atomic_text(WRAPPER, '''#!/bin/bash
# Managed by ~/.agents/skills/update-grok-bot/scripts/update-grok-bot.py
set -e
export ELECTRON_OZONE_PLATFORM_HINT="${ELECTRON_OZONE_PLATFORM_HINT:-wayland}"
export NIXOS_OZONE_WL="${NIXOS_OZONE_WL:-1}"
exec "$HOME/.local/share/grok-bot/current.AppImage" \\
  --ozone-platform=wayland \\
  --enable-features=UseOzonePlatform,WaylandWindowDecorations \\
  --enable-wayland-ime \\
  "$@"
''', 0o755)
    atomic_text(DESKTOP, f'''[Desktop Entry]
Name=Grok Bot
Comment=Grok Bot desktop agent (upstream AppImage)
Exec="{WRAPPER}" %U
TryExec={WRAPPER}
Icon=grok-bot
Terminal=false
Type=Application
Categories=Development;
MimeType=x-scheme-handler/grokbot;x-scheme-handler/sand;
StartupWMClass=Grok Bot
StartupNotify=true
Keywords=Grok;AI;Agent;
''', 0o644)
    for tool, args in [("desktop-file-validate", [str(DESKTOP)]),
                       ("update-desktop-database", [str(DESKTOP.parent)])]:
        if shutil.which(tool):
            subprocess.run([tool, *args], check=True)


def launch():
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "appimage.log").open("a") as log:
        child = subprocess.Popen([str(WRAPPER)], stdin=subprocess.DEVNULL,
                                 stdout=log, stderr=log, start_new_session=True)
    time.sleep(5)
    if child.poll() is not None:
        raise RuntimeError(f"App exited after launch; inspect {STATE / 'appimage.log'}. Installation and backup retained.")
    print(f"Launched Grok Bot (PID {child.pid}).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Only report installed/latest versions; do not quit or install")
    parser.add_argument("--no-launch", action="store_true", help="Update without reopening Grok")
    parser.add_argument("--force", action="store_true", help="Reinstall even if already current")
    args = parser.parse_args()
    if not shutil.which("curl"):
        raise RuntimeError("curl is required.")
    if os.uname().machine != "x86_64":
        raise RuntimeError("This updater supports x86-64 Linux only.")
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "update.lock").open("w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RuntimeError("Another Grok update is in progress.")
        version, url = latest_release(curl("--max-time", "60", PAGE).stdout)
        installed = installed_version()
        print(f"Installed AppImage: {installed or 'unknown'}; latest stable: {version}", flush=True)
        print(f"Official download: {url}", flush=True)
        if args.check:
            return
        if installed and tuple(map(int, installed.split('.'))) > tuple(map(int, version.split('.'))):
            raise RuntimeError("Installed version is newer than the page; refusing to downgrade.")
        if installed == version and CURRENT.is_symlink() and CURRENT.exists() and not args.force:
            print("Already up to date; nothing changed.")
            return
        ROOT.mkdir(parents=True, exist_ok=True)
        target = ROOT / f"Grok_Bot_{version}.AppImage"
        fd, name = tempfile.mkstemp(prefix=".download-", dir=ROOT)
        os.close(fd)
        part = Path(name)
        try:
            print("Downloading before quitting the running app...", flush=True)
            curl("--max-time", "600", "--output", str(part), url)
            with part.open("rb") as handle:
                magic = handle.read(11)
            if magic[:4] != b"\x7fELF" or magic[8:11] != b"AI\x02":
                raise RuntimeError("Download is not a type-2 ELF AppImage; refusing to install.")
            digest = hashlib.sha256(part.read_bytes()).hexdigest()
            print(f"SHA256 (local integrity record, not publisher verification): {digest}")
            quit_grok()
            backup = ROOT / "backups" / time.strftime(f"pre-{version}-%Y%m%d-%H%M%S")
            backup.mkdir(parents=True, mode=0o700)
            config = Path(os.environ.get("XDG_CONFIG_HOME", str(HOME / ".config"))) / "Grok Bot"
            if config.exists():
                shutil.copytree(config, backup / "Grok Bot", symlinks=True)
            for source in (WRAPPER, DESKTOP):
                if source.exists():
                    shutil.copy2(source, backup / source.name)
            metadata = {"previous_version": installed, "previous_target": os.readlink(CURRENT) if CURRENT.is_symlink() else None,
                        "new_version": version, "url": url, "sha256": digest}
            (backup / "update.json").write_text(json.dumps(metadata, indent=2) + "\n")
            print(f"Backup: {backup}", flush=True)
            # Versioned images and an atomic symlink keep the previous image available.
            part.chmod(0o755)
            os.replace(part, target)
            temporary = ROOT / f".current-{os.getpid()}"
            temporary.symlink_to(target.name)
            os.replace(temporary, CURRENT)
            integrate()
            print(f"Installed Grok Bot {version}: {target}", flush=True)
            if not args.no_launch:
                launch()
        finally:
            part.unlink(missing_ok=True)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, OSError, subprocess.CalledProcessError) as error:
        raise SystemExit(f"Update failed: {error}")
