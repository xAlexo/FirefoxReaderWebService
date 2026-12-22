# Design

## Context

See `proposal.md` for the leak and production impact. Playwright's Node driver creates `playwright_firefoxdev_profile-*` and `playwright-artifacts-*` with `mkdtemp()` under the driver's temporary directory during a Firefox launch. The Python launch API can accept an explicit `artifacts_dir`, but it cannot set the profile directory. The profile location follows the driver process's `TMPDIR`.

Camoufox starts a Playwright driver for each context manager. The pool keeps one Camoufox context per worker thread and closes it on retry, recycle, or shutdown. The FastAPI lifespan starts the pool before serving traffic and shuts it down before exit. Tests use fake browsers and must not launch a real browser or use the network.

## Goals / Non-Goals

**Goals:**

- Isolate new browser temporary files so cleanup has a small, owned target.
- Release known artifact directories at browser teardown and on failed launches.
- Reclaim stale profiles, artifacts, and dead process workspaces with bounded disk use.
- Fail closed when active ownership cannot be checked.

**Non-Goals:**

- Patching Playwright or Camoufox internals to change how they create profile directories.
- Adding a monitoring service, database, or external dependency.
- Cleaning temporary files not created by Playwright under these known prefixes.
- Changing browser pooling, retry counts, queue limits, proxy selection, or endpoint behavior.

## Decisions

### Use a locked workspace per service process

At startup, create `<system temp>/firefox-reader/<pid>-<random>/` and hold an exclusive non-blocking `flock` on an owner marker file in that directory for the process lifetime. Set `TMPDIR` to this workspace before the pool starts so new Playwright drivers create profile and artifact directories there.

A lock is better than trusting a PID: a restarted container can reuse a PID, while a held lock proves a live owner. Another process may remove a workspace only after acquiring its lock and confirming the workspace is older than the grace age. A locked workspace is skipped without reading its contents. This prevents one service process from deleting another process's active profile even during a rolling deploy.

The process-wide `TMPDIR` change can move other temporary files into the workspace. Capture the system temp root before changing it, and scope cleanup to known Playwright names plus dead workspaces. The alternative — sweeping shared `/tmp` with age checks only — cannot reliably protect long-lived active profiles or distinguish other services' Playwright directories.

### Assign an explicit artifact directory to every browser launch

Pass an `artifacts_dir` under the service workspace when creating each Camoufox context. The worker owns that path and removes it after the browser closes or the launch attempt fails, including when `__enter__` raises. Register it as active before launch so the sweeper skips it even before it is populated.

This makes artifact cleanup deterministic. It does not eliminate Playwright-created profile directories on failed launches, so the stale sweeper remains necessary.

### Sweep stale entries with age, ownership, and live-process checks

Run one sweep at startup and then periodically in the FastAPI lifespan. Default to a one-hour grace age and a 15-minute interval. Sweep matching direct children in the service workspace, in unlocked dead workspaces, and the legacy top-level `playwright_firefoxdev_profile-*` and `playwright-artifacts-*` entries directly under the system temp root.

An entry is removable only when all checks pass:

1. Its name has an exact expected prefix and its parent is an allowed cleanup root.
2. It is a directory, not a symlink or file, checked without following links.
3. Its modification age exceeds the grace age.
4. It is not in the in-process active artifact set.
5. No live browser process references it. On Linux, inspect `/proc/*/cmdline` and open file descriptors for references to the candidate path; Playwright launches Firefox with `--profile <path>`. If process metadata cannot be read, fail closed and skip the entry.

For legacy top-level entries, also skip the sweep when a live browser process that is not owned by this service exists; this avoids touching artifact directories from an old-version process during an upgrade. Cleanup removes entries recursively only after these checks.

The grace age protects an in-flight launch whose directory exists before its Firefox process is visible. The live-process check protects an active profile older than the grace age. The lock protects whole workspaces between service processes.

### Keep cleanup non-fatal and shut down in order

Cleanup errors and unavailable process metadata are logged and do not fail startup or requests. The lifespan starts the workspace and sweeper before the pool, and on shutdown stops the sweeper, drains and closes pool workers, removes the now-owned workspace, then releases the lock. A crashed process leaves its unlocked workspace for the next startup sweep.

## Risks / Trade-offs

- [A leaked profile remains for up to the grace age plus sweep interval] → With the 3/day production rate and a 4 GiB tmpfs, the retained set stays small; startup removes existing stale directories immediately.
- [Linux `/proc` inspection is unavailable or restricted] → Fail closed for entries without a lock-protected owner; explicit artifact cleanup and dead workspace reaping still work.
- [Setting `TMPDIR` process-wide affects other temporary files] → Capture the original temporary root first and only sweep known Playwright prefixes or dead workspaces.
- [A launch creates a directory after a sweep checks the process list] → The grace age keeps new entries out of the same sweep; active profiles are checked again on later sweeps.
- [Removing a workspace races with browser shutdown in another process] → Never remove a locked workspace; graceful shutdown closes all local browsers before removing its own workspace.
