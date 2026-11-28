# Upstream

- Repository: https://github.com/marimo-team/marimo-pair
- Tag: `v0.1.0`
- Commit: `bd99ed177ea898b9e8ca627ecc6dee2972ffc5ca`
- Source directory: `skills/marimo-pair/`
- License: Apache-2.0; the upstream repository license is included in `LICENSE`.
- Runtime: use the native `marimo pair` CLI with marimo 0.26 or newer.
- Local deviations:
  - Omitted the deprecated `scripts/discover-servers.sh` and
    `scripts/execute-code.sh`; use the native CLI instead.
  - Replaced the stale `execute-code` reference in `reference/gotchas.md` with
    `marimo pair execute`, preserving its scratchpad explanation.
