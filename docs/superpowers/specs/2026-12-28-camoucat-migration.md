# Camoucat migration design

## Problem

Camoufox 0.5.6 launches `camoufox-bin`. Browser release `159.0-beta.48` ships the renamed `camoucat-bin`, so every request failed with `CamoufoxNotInstalled` and produced three high-volume Bugsink issues.

## Design

- Use `camoucat==0.5.12` in `pyproject.toml`; `uv.lock` keeps all transitive Python dependencies pinned.
- Import `Camoucat` from `camoucat.sync_api` in the reader and browser pool.
- Pass `telemetry=False` to every launch; Camoucat telemetry is vendor reporting and is off for this service.
- In the Dockerfile, pin `python:3.13.18-slim-trixie` for both stages and `ghcr.io/astral-sh/uv:0.14.0`.
- Run `python -m camoucat fetch`; the package installs the browser recorded in its `browser-pin.json`.
- After trimming non-Linux font groups under `/root/.cache/camoucat`, run `launch_path()` during the build. A missing or mismatched binary fails the build instead of reaching production.

## Verification

- Unit tests cover the renamed patch targets, disabled telemetry, and browser process detection for `camoucat-bin`.
- A local Docker build fetched `Camoucat v159.0-beta.48`, passed the build-time `launch_path()` check, and launched the browser against an inline `data:` page without network access.
