# GENESIS local autonomous production

The production runtime does not call GitHub Actions, GitHub API, or any cloud CI runner. GitHub is only the source-code repository; rendering runs on the machine that checks out this repository.

Requirements: Python 3.10+, FFmpeg (ffmpeg and ffprobe on PATH), the repository's existing render dependencies and production assets.

Run once:
python GENESIS/production/apo-chemu/local_production_supervisor.py --once

Run continuously and resume after reboot:
python GENESIS/production/apo-chemu/local_production_supervisor.py --daemon

Force rebuild:
python GENESIS/production/apo-chemu/local_production_supervisor.py --force --once

The supervisor persists job state in SQLite, validates the canonical shot queue, runs the local renderer, retries failures up to three times, verifies video+audio streams, measures runtime (260s +/-1s), and records SHA-256 plus ffprobe evidence. Human creative sign-off remains separate and cannot be fabricated by automation.

Linux service template: copy genesis-production.service to /etc/systemd/system/, adjust the checkout path and service user, then run systemctl daemon-reload && systemctl enable --now genesis-production.service.

This commit adds the local runtime and deployment template. It does not install or start the service on a workstation; deployment must be performed on the actual production machine.
