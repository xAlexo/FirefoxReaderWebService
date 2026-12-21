# Proposal

## Why

Firefox Reader can leave `playwright_firefoxdev_profile-*` and `playwright-artifacts-*` directories in `/tmp` after failed browser launches. By 2026-12-16 the container had 104 profiles and 101 artifact directories using about 17 GiB. Production `/tmp` is now a 4 GiB tmpfs, so continued leakage can fill it and stop the service.

## What Changes

- Give new browser launches a service-owned temporary workspace so Playwright profile and artifact directories are isolated from unrelated `/tmp` entries.
- Release each browser's artifact directory after the browser closes or a launch fails.
- Sweep stale Playwright profile and artifact directories at startup and on a short schedule, including legacy directories left directly in `/tmp`.
- Never remove a directory used by a live browser or a current worker, and never follow symlinks during cleanup.
- Log cleanup failures without failing startup or requests.
- Add mock-based tests for stale cleanup, active-directory protection, failure tolerance, and repeated launch/close cycles.

## Capabilities

### New Capabilities

- `browser-temp-lifecycle`: Ownership, release, and stale cleanup of Playwright profile and artifact directories created by the service.

### Modified Capabilities

None.

## Impact

- Affects browser startup/shutdown in `reader_web_service`, the FastAPI lifespan, and browser-pool tests.
- Adds no runtime dependency and no change to HTTP routes, response shapes, proxy routing, Sentry behavior, or queue limits.
- Cleanup depends on Linux process metadata in the container to identify profiles held by live browser processes.
- Does not change Docker resource limits or deployment configuration.
