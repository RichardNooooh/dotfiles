# Dotfiles

## Live checkout

This checkout backs live configs under `~/.config` and elsewhere in `$HOME`. Resolve symlinks before treating a
change as repo-only. Read-only checks do not require pausing any watchers.

- **Isolate Git hooks.** Run `pre-commit` and hook-enabled commits in a scratch checkout that does not back `$HOME`.
  Pre-commit can temporarily check out the index and reapply unstaged changes, including to live files excluded from
  the commit. Do not use `git stash` or a checkout in the live tree to isolate hook input. When bringing verified
  commits back, preserve unrelated staged and unstaged changes without checking out files.
- **Clean up scratch work.** After verifying the result in the live checkout, remove the scratch checkouts,
  temporary files, and hook patches you created. Keep user files and requested backups. If a failed operation
  needs a recovery copy, report its exact path and why it must remain.

## Hyprland hot reload

For intentional changes to live Hyprland config, including single-file edits:

1. Identify the running compositor and pin its instance with `hyprctl -i`. Read and record
   `hyprctl -i "$instance" -j getoption misc:disable_autoreload`. Prepare and validate the complete change away from
   the live config, and keep a copy of the files you will replace.
2. Pause hot reload in memory with the Lua command below. Before the first write, verify the option reads `true`
   **and** the compositor no longer watches the affected files or directories (check `/proc/<pid>/fdinfo` for
   inotify watches). If you cannot verify the pause, restore the original setting and stop without writing.

   ```sh
   hyprctl -i "$instance" eval 'hl.config({ misc = { disable_autoreload = true } })'
   ```

3. Replace the intended files atomically and verify the full set before issuing one `hyprctl -i "$instance" reload`.
   Check `hyprctl -i "$instance" configerrors`. If installation or activation fails, confirm the watcher is paused
   again, restore and verify the previous files, then reload and check errors again. If you cannot restore a complete
   set, keep hot reload paused and report the blocker rather than loading a mix of old and new files.
4. Read back the auto-reload setting after activation or rollback. If it differs from the original, restore it with
   the same Lua command using the original boolean. When auto-reload was enabled, verify Hyprland is watching the
   current files again. Keep the pause out of the config files; do not stop or restart the desktop to apply a change.
