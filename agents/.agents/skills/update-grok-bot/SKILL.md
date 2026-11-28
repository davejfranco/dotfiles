---
name: update-grok-bot
description: Update Dave's Grok Bot desktop AppImage on Arch/Omarchy from the official Cursor download page. Use when asked to update, upgrade, check the latest version, or reinstall Grok Bot. Downloads the latest stable Linux x64 AppImage, gracefully quits the desktop app, backs up app data, updates the user launcher, and reopens it. Not for the unrelated grok CLI.
---

# Update Grok Bot

Use the bundled Python script rather than manually editing versioned URLs or installing Debian/RPM packages. Resolve script paths relative to this skill directory.

## Commands

Check the installed AppImage and latest official stable version without quitting or installing:

```bash
python3 ~/.agents/skills/update-grok-bot/scripts/update-grok-bot.py --check
```

Update and reopen:

```bash
python3 ~/.agents/skills/update-grok-bot/scripts/update-grok-bot.py
```

Update but leave the app closed:

```bash
python3 ~/.agents/skills/update-grok-bot/scripts/update-grok-bot.py --no-launch
```

Repair/reinstall the same version:

```bash
python3 ~/.agents/skills/update-grok-bot/scripts/update-grok-bot.py --force
```

A normal update skips all installation work when the managed `current.AppImage` is already current. The first run migrates the old hardcoded wrapper to the stable symlink even if its version is current. `--check` only makes a network request and creates the updater state/lock file.

## Workflow and safeguards

1. Fetch `https://cursor.com/download/bot` and parse actual HTML download anchors; do not guess the version or release hash.
2. Accept only stable HTTPS links on `downloads.cursor.com` for `linux/x64/Grok_Bot_<version>.AppImage`; refuse unsupported architecture and downgrades.
3. Download completely to a temporary file before touching the running app. Require ELF/type-2 AppImage magic. Record a local SHA-256, which is **not** a publisher signature or checksum verification.
4. Match the current user's Grok desktop main processes by executable path. Send SIGTERM and wait up to 30 seconds. Never kill the unrelated `grok` CLI, never use broad `pkill`, and never force SIGKILL. Abort if the desktop does not quit.
5. Back up `${XDG_CONFIG_HOME:-~/.config}/Grok Bot`, the existing wrapper and desktop entry, and update metadata to a private timestamped backup directory.
6. Install the versioned image under `~/.local/share/grok-bot/`, atomically switch `current.AppImage`, and write the wrapper and desktop launcher. Retain old AppImages and backups.
7. Validate the desktop entry and refresh the user desktop database when those tools are available. Launch with Wayland flags and log output to `~/.local/state/grok-bot/appimage.log`. Check that the launched process remains alive after five seconds; this is not a full UI/functionality test.

Do not use sudo, modify `/usr/share/omarchy/`, uninstall the packaged fallback, disable Electron's sandbox, or update the whole OS for this task. Do not launch the old and new versions simultaneously against the same profile. Tell the user that their running app will close/reopen before executing an update.

## Installed paths

- Images: `~/.local/share/grok-bot/Grok_Bot_<version>.AppImage`
- Current image: `~/.local/share/grok-bot/current.AppImage`
- Command wrapper: `~/.local/bin/grok-bot`
- User desktop override: `~/.local/share/applications/grok-bot.desktop`
- Backups: `~/.local/share/grok-bot/backups/pre-<version>-<timestamp>/`
- Logs/lock: `~/.local/state/grok-bot/`
- Packaged fallback, unchanged: `/usr/bin/grok-bot`

The icon currently comes from the installed Omarchy package. Omarchy updates do not update this separate AppImage or change which image the user wrapper opens.

## Failure and recovery

- If page parsing/download fails, leave the current installation alone; inspect the official page rather than switching to unofficial downloads.
- If quitting times out, ask the user to quit Grok manually and retry. Do not force termination.
- If installation or launch fails after backup, report the exact failure, backup path, and log path. Do not claim success simply because a download completed. Files are individually atomic, not one transactional installation; a retry with `--force` can repair integration.
- For rollback, first quit Grok. Read the chosen backup's `update.json` and inspect the saved wrapper. If `previous_target` exists, atomically point `current.AppImage` back to it; restore the saved wrapper and desktop entry. For the initial migration, the saved wrapper already points directly at its previous versioned image.
- Restore app data only with explicit user approval: it can discard work/settings created since the backup. Preserve the current profile before replacing it.
- To revert to Omarchy-managed launching, back up then remove the user wrapper and desktop override and refresh the user desktop database. `/usr/bin/grok-bot` then becomes the fallback command. Consider profile compatibility before launching an older package.

After an update, report the installed version, whether the app reopened, and where the backup is. If already current, say so without restarting it.
