#!/usr/bin/env python3
# slackyank - when Slack's unread badge goes up, drag Slack to the front.
import json
import os
import re
import shutil
import subprocess
import sys
import time

SLACK_ID = "com.tinyspeck.slackmacgap"
BADGE = re.compile(r'"StatusLabel"=\{\s*"label"="([^"]*)"')
STATE_PATHS = (
    "~/.config/Slack/storage/root-state.json",
    "~/snap/slack/current/.config/Slack/storage/root-state.json",
    "~/.var/app/com.slack.Slack/config/Slack/storage/root-state.json",
    "%APPDATA%/Slack/storage/root-state.json",
)


def read_badge():
    # Empty output: Slack is not running. None, not 0, so a restart is not a rise.
    out = subprocess.run(["/usr/bin/lsappinfo", "-all", "info", SLACK_ID],
                         capture_output=True, text=True).stdout
    if not out.strip():
        return None
    # Missing label, kCFNULL or "" = caught up. Bullet = unread but no mention.
    m = BADGE.search(out)
    digits = "".join(c for c in m.group(1) if c.isdigit()) if m else ""
    return int(digits) if digits else 0


def read_state(path):
    # Slack rewrites this file in place, so a torn or odd-shaped read is normal.
    try:
        with open(path, encoding="utf-8") as f:
            teams = json.load(f)["webapp"]["teams"]
        return sum((t.get("unreads") or {}).get("unreadHighlights") or 0
                   for t in teams.values())
    except Exception:
        return None


def focus_linux():
    exe = shutil.which("slack")
    subprocess.Popen([exe] if exe else ["flatpak", "run", "com.slack.Slack"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                     start_new_session=True)


def main():
    if sys.platform == "darwin":
        read, source = read_badge, "lsappinfo badge"
        focus = lambda: subprocess.run(["/usr/bin/open", "-b", SLACK_ID])
    elif sys.platform == "win32" or sys.platform.startswith("linux"):
        focus = focus_linux
        if sys.platform == "win32":
            focus = lambda: os.startfile("slack://open")
        for path in STATE_PATHS:
            path = os.path.expanduser(os.path.expandvars(path))
            if os.path.isfile(path):
                break
        else:
            sys.exit("slackyank: no Slack state file. Tried: " + ", ".join(STATE_PATHS))
        read, source = lambda: read_state(path), path
    else:
        sys.exit("slackyank: unsupported platform " + sys.platform)

    last = read()
    if "--probe" in sys.argv:
        print("slackyank probe: %s -> %s"
              % (source, "unreadable" if last is None else last))
        return
    print("slackyank: watching %s, unread now %s. ctrl-c to stop."
          % (source, last), flush=True)
    while True:
        time.sleep(2)
        count = read()
        if count is None:
            continue
        if last is not None and count > last:
            focus()
        last = count


try:
    main()
except KeyboardInterrupt:
    print()
