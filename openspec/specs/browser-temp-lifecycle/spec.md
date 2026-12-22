# browser-temp-lifecycle Specification

## Purpose

Keep Playwright browser temporary data bounded and isolated so failed launches cannot exhaust the container temporary filesystem or delete browser data still in use.

## Requirements

### Requirement: Isolated browser temporary workspace
The service SHALL place new Playwright profile and artifact directories under a service-owned temporary workspace instead of directly in the system temporary directory.

#### Scenario: Browser launch uses the service workspace
- **WHEN** the service launches a Camoufox browser
- **THEN** the Playwright profile and artifact directories created for that browser are under the service workspace

#### Scenario: Workspace is owned by one service process
- **WHEN** a service process creates its workspace
- **THEN** it holds an ownership marker that another service process treats as active while the owner is alive

### Requirement: Release browser artifact directories
The service SHALL remove the artifact directory it assigns to a browser after that browser closes and after a browser launch attempt fails.

#### Scenario: Browser is discarded after normal use
- **WHEN** a worker closes or recycles its browser
- **THEN** the artifact directory assigned to that browser is removed

#### Scenario: Browser launch fails
- **WHEN** a browser launch raises an operational error or timeout
- **THEN** the artifact directory assigned to that attempt is removed before the worker retries or returns

### Requirement: Remove stale Playwright temporary directories
At startup and periodically, the service SHALL remove stale directories with the `playwright_firefoxdev_profile-` or `playwright-artifacts-` prefix, including legacy directories directly in the system temporary directory.

#### Scenario: Stale directory is removed
- **WHEN** a matching directory is older than the configured grace age and is not in use
- **THEN** the cleanup removes that directory and its contents

#### Scenario: Recent directory is kept
- **WHEN** a matching directory is newer than the configured grace age
- **THEN** the cleanup leaves it in place

#### Scenario: Legacy directories are reclaimed
- **WHEN** a service starts with stale matching directories directly in the system temporary directory
- **THEN** the startup cleanup removes those that pass the age and active-use checks

### Requirement: Protect active browser data
Cleanup MUST NOT remove a profile referenced by a live browser process, an artifact directory owned by an active worker, or another service process's locked workspace. Cleanup MUST NOT follow symlinks or remove non-directory entries.

#### Scenario: Active profile is skipped
- **WHEN** a matching profile directory is still referenced by a live browser process
- **THEN** cleanup keeps the directory even when its age exceeds the grace age

#### Scenario: Active worker artifact directory is skipped
- **WHEN** a matching artifact directory belongs to a browser still owned by a worker
- **THEN** cleanup keeps the directory

#### Scenario: Live process workspace is skipped
- **WHEN** another service process holds the ownership marker for a workspace
- **THEN** cleanup does not inspect or remove entries in that workspace

#### Scenario: Unsafe path is skipped
- **WHEN** a matching name is a symlink, file, or path outside the cleanup root
- **THEN** cleanup leaves it untouched

### Requirement: Cleanup failure is non-fatal
Cleanup failures SHALL be logged and MUST NOT prevent service startup, stop request handling, or prevent cleanup of other eligible directories.

#### Scenario: One directory cannot be removed
- **WHEN** removing one eligible directory fails
- **THEN** the service logs the failure and continues the sweep and normal operation

### Requirement: Process workspace is released on shutdown
On graceful shutdown, the service SHALL remove its empty browser workspace after all browser workers stop. If a process exits without shutdown cleanup, a later service process SHALL reclaim that workspace after its ownership marker is no longer held and it exceeds the grace age.

#### Scenario: Graceful shutdown removes workspace
- **WHEN** the service shuts down cleanly after closing its browsers
- **THEN** its temporary workspace is removed

#### Scenario: Crashed process workspace is reclaimed
- **WHEN** a later service process finds an unlocked workspace older than the grace age
- **THEN** startup cleanup removes that workspace

### Requirement: Repeated failed launches remain bounded
After the grace age and cleanup interval, repeated failed browser launches SHALL NOT leave an unbounded number of Playwright profile or artifact directories.

#### Scenario: Repeated launch failures are swept
- **WHEN** browser launches repeatedly fail and the cleanup interval elapses
- **THEN** no stale profile or artifact directories from those failures remain beyond the configured grace age
