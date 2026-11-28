# Dotfiles

## Live checkout

This checkout backs live configs under `~/.config` and `$HOME`. Resolve symlinks before treating edits as repo-only.

- **Isolate Git hooks:** Run `pre-commit` and hook-enabled commits in a scratch checkout that does not back `$HOME`
  (never `git stash` or checkout in the live tree). Bring verified commits back without clobbering unrelated changes.
- **Clean up scratch work:** After verifying in the live checkout, delete temporary checkouts, files, and hook patches.
  If a failure requires keeping a recovery copy, report its path and why.

## Hyprland hot reload

For any intentional edit to live Hyprland config:

1. Pin the compositor with `hyprctl -i "$instance"`, record
   `hyprctl -i "$instance" -j getoption misc:disable_autoreload`, prepare/validate the full change away from live
   files, and keep a backup of files being replaced.
2. Pause auto-reload in memory (never in config files):

   ```sh
   hyprctl -i "$instance" eval 'hl.config({ misc = { disable_autoreload = true } })'
   ```

   Verify it reads `true` and `/proc/<pid>/fdinfo` shows no inotify watches on affected paths; otherwise restore and
   abort.
3. Replace files atomically, verify the full set, run one `hyprctl -i "$instance" reload`, and check
   `hyprctl -i "$instance" configerrors`. On failure, confirm pause, restore the full backup, reload, and recheck (if
   rollback is incomplete, stay paused and report).
4. Restore the original `disable_autoreload` value; if it was enabled, verify watches return on the new files. Never
   stop or restart the desktop.
