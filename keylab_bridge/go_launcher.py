"""Locate and start GrandOrgue for the graphical bridge.

CHANGELOG
2026-11-29  GrandOrgue launch options (v2.0.9-103): launch_enabled / relaunch_enabled (config.yaml keys), stop_grandorgue (polite close, never a kill), restart_grandorgue.
2026-11-12  Does not start a second GrandOrgue when one is already running.
"""

import os
import shutil
import subprocess
import sys
import time

from keylab_bridge.instance import grandorgue_running


def find_grandorgue():
    names = ("GrandOrgue.exe", "GrandOrgue") if sys.platform == "win32" else ("GrandOrgue", "grandorgue")
    for name in names:
        executable = shutil.which(name)
        if executable:
            return executable

    if sys.platform == "win32":
        roots = (
            os.environ.get("ProgramFiles"),
            os.environ.get("ProgramFiles(x86)"),
            os.environ.get("ProgramW6432"),
        )
        relative_paths = (
            os.path.join("GrandOrgue", "bin", "GrandOrgue.exe"),
            os.path.join("GrandOrgue", "GrandOrgue.exe"),
        )
        for root in dict.fromkeys(path for path in roots if path):
            for relative_path in relative_paths:
                candidate = os.path.join(root, relative_path)
                if os.path.isfile(candidate):
                    return candidate
    elif sys.platform == "darwin":
        candidate = "/Applications/GrandOrgue.app/Contents/MacOS/GrandOrgue"
        if os.path.isfile(candidate):
            return candidate

    return None


def _truthy(value, default):
    if value is None:
        return default
    return str(value).strip().lower() not in ("false", "0", "no", "off", "")


def launch_enabled(raw):
    """config.yaml launch_grandorgue (default true): start GrandOrgue together with the bridge."""
    return _truthy(raw.get("launch_grandorgue"), True)


def relaunch_enabled(raw):
    """config.yaml relaunch_grandorgue_on_change (default false): restart GrandOrgue when another organ is chosen."""
    return _truthy(raw.get("relaunch_grandorgue_on_change"), False)


def stop_grandorgue(timeout=12.0):
    """Ask GrandOrgue to close (a normal close request, never a kill) and wait for it. True when it is gone."""
    if not grandorgue_running():
        return True
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/IM", "GrandOrgue.exe"], capture_output=True, timeout=8, creationflags=0x08000000)
        else:
            subprocess.run(["pkill", "-TERM", "-ix", "GrandOrgue"], capture_output=True, timeout=8)
    except (OSError, subprocess.SubprocessError):
        return False
    end = time.time() + timeout
    while time.time() < end:
        time.sleep(0.6)
        if not grandorgue_running():
            return True
    return False


def restart_grandorgue(organ_path=""):
    """Close a running GrandOrgue and start it again with the organ file. Returns a message for the log."""
    if not stop_grandorgue():
        return "GrandOrgue did not close (it may be asking to save something); close it yourself and start it again."
    warning = start_grandorgue(organ_path)
    return warning or "GrandOrgue restarted" + (f" with {os.path.basename(organ_path)}." if organ_path else ".")


def start_grandorgue(organ_path=""):
    if grandorgue_running():                      # GrandOrgue is already up (the bridge was not): do not start a second one
        return "GrandOrgue is already running, so it was not started again (load the organ in that window)."
    executable = find_grandorgue()
    if not executable:
        raise FileNotFoundError("GrandOrgue executable was not found")

    command = [executable]
    warning = None
    if organ_path:
        if os.path.isfile(organ_path):
            command.append(organ_path)
        else:
            warning = f"Configured GrandOrgue organ file was not found: {organ_path}"

    subprocess.Popen(command, close_fds=True)
    return warning
