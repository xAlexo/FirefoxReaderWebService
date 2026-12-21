# Tasks

## 1. Temporary workspace and cleanup primitives

- [x] 1.1 Add a `browser_temp` module that creates a per-process workspace, captures the original temp root, sets `TMPDIR`, holds an exclusive owner lock, and removes its workspace on clean shutdown. Verify with unit tests for lock exclusion, unlocked workspace reaping, and cleanup after release.
- [x] 1.2 Add the stale sweep helper with exact prefix matching, grace-age checks, no-symlink traversal, allowed-root containment, active-path skipping, live-process reference checks, fail-closed behavior when process metadata is unavailable, and per-entry error logging. Verify with temp-directory tests that stale entries are removed, recent/active/unsafe entries are kept, and one removal failure does not stop the sweep.

## 2. Browser lifecycle integration

- [x] 2.1 Assign an explicit artifact directory under the workspace for each Camoufox launch in both the pool and standalone read path, register it as active before launch, and remove it after browser close or failed launch. Verify with fake Camoufox tests that artifact directories are released on success, operational failure, and exhausted retries without touching active profiles.
- [x] 2.2 Start the workspace and sweeper before the browser pool in the FastAPI lifespan, run the startup legacy sweep, schedule periodic sweeps off the event loop, and stop the sweeper before pool shutdown and workspace removal. Verify with lifespan tests using fake pools and temporary directories; no real browser launch.

## 3. Integration checks and documentation

- [x] 3.1 Add a repeated failed-launch integration test with fake browsers that creates Playwright-like profile and artifact directories, advances time or injects the grace boundary, runs the sweeper, and confirms no stale directories accumulate while active worker directories remain.
- [x] 3.2 Document the temporary-workspace and cleanup behavior in the README, including the cleanup age/interval and that active browser directories are preserved. Verify the documented behavior matches the implemented constants and tests.
- [x] 3.3 Run `uv run pytest -q`, `ruff format --check` and `ruff check` on changed Python paths; confirm existing endpoint, proxy-routing, and pool tests still pass and no real browser or network traffic is used.
