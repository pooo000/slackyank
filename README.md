# slackyank

Watches Slack's unread badge. When it goes up, it drags Slack to the front of your
screen, whatever you were doing. A notification you cannot ignore.

No Slack app, no token, no login, no dependencies. Just Python 3 and the badge count.
The yank itself is verified on macOS; see the limits at the bottom for the other two.

## Run it

```
python3 slackyank.py
```

Leave that terminal open. Stop it with ctrl-c.

## Check it works first

```
python3 slackyank.py --probe
```

This prints the unread count once and exits. Open a Slack DM so you have exactly one
unread, run it, and confirm the number matches the red badge on your Slack icon. If it
says `0` while your badge shows a number, stop and fix that before trusting the tool.
`unreadable` means Slack is not running yet.

Then test the yank, which `--probe` does not touch: start the tool, switch to another
app, and have a colleague DM you. Slack should come to the front, not just flash.

## Setup per OS

**macOS** - nothing to install. Reads the badge from `lsappinfo`, focuses with `open`.
No Accessibility or automation permission needed.

**Linux** - nothing to install. Reads Slack's own state file, so detection works the
same under X11, Wayland, snap and flatpak. The focus steal does not: see the limits.

**Windows** - nothing to install. Reads the same state file, focuses with the `slack://`
deep link, which opens your default workspace even if the DM is in another one.

If `--probe` on Linux or Windows says `no Slack state file`, it prints the paths it
tried. Sign in to Slack desktop once so the file exists, then find yours with:

```
ls ~/.config/Slack/storage/root-state.json            # Linux deb/rpm
dir $env:APPDATA\Slack\storage\root-state.json        # Windows PowerShell
```

## Run it on login

**macOS** - save as `~/Library/LaunchAgents/com.local.slackyank.plist`, then
`launchctl load ~/Library/LaunchAgents/com.local.slackyank.plist`:

```xml
<plist version="1.0"><dict>
  <key>Label</key><string>com.local.slackyank</string>
  <key>ProgramArguments</key>
  <array><string>/usr/bin/python3</string><string>/FULL/PATH/TO/slackyank.py</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
</dict></plist>
```

**Linux** - save as `~/.config/autostart/slackyank.desktop`:

```
[Desktop Entry]
Type=Application
Name=slackyank
Exec=python3 /FULL/PATH/TO/slackyank.py
```

**Windows** - press Win+R, run `shell:startup`, and put a shortcut in that folder
pointing at `pythonw.exe C:\FULL\PATH\TO\slackyank.py`.

Nothing restarts it on Linux or Windows if it dies, and under `pythonw` or an autostart
entry there is no console to print why. Add the login entry only once it works by hand.

## Known limits

Read these before you blame the tool.

- **It yanks on DMs and mentions, not on channel chatter.** The number it watches is
  Slack's highlight count - DMs, @-mentions, keywords, followed-thread replies. Plain
  unread channel activity shows as a dot, which counts as zero here and never yanks.
- **Starting Slack can yank you once.** While Slack is down the count reads as
  unreadable and is skipped, so a quit and restart on its own is quiet. But if DMs
  arrived while it was down, the count really did go up, and you get one yank.
- **Windows and Linux are unverified on real hardware.** The macOS path was tested
  against a live badge. The other two were derived from Slack's state file, whose shape
  was confirmed on macOS but never run on a Windows or Linux box. There may also be a
  few seconds of lag between a DM arriving and Slack writing the file.
- **The focus steal can be refused.** Your window manager decides, not this tool.
  GNOME/Mutter and Windows both refuse to raise a window for a background process that
  has had no recent user input, and flash the taskbar instead. If yanks only flash, that
  is the refusal, not a bug. On an X11 Linux session, `sudo apt install wmctrl` and
  swapping the focus call for `wmctrl -x -a slack.Slack` tends to win more often. On
  Wayland (`echo $XDG_SESSION_TYPE` to check) wmctrl cannot see other apps' windows at
  all, and no outside process can raise Slack, so expect a demand for attention at best.
- **A minimised window may not come back.** On macOS, Slack minimised to the Dock, and on
  Linux, Slack closed to the tray, may stay put while the app activates behind it.
- **It polls every 2 seconds.** Cheap (about 6 ms a poll) but not instant, and a DM that
  arrives and gets read inside the same 2 seconds never yanks. Change the `time.sleep(2)`
  in the loop if you want.
