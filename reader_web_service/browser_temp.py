"""Owned temporary workspace and stale Playwright directory cleanup.

Each service process creates a workspace under ``<system temp>/firefox-reader``
and holds an exclusive ``flock`` on its owner marker. ``TMPDIR`` points at that
workspace so Playwright profile directories stay out of shared ``/tmp``.
"""

import fcntl
import os
import secrets
import shutil
import stat
import tempfile
import threading
import time
from pathlib import Path

from loguru import logger as _log

PLAYWRIGHT_PROFILE_PREFIX = 'playwright_firefoxdev_profile-'
PLAYWRIGHT_ARTIFACTS_PREFIX = 'playwright-artifacts-'
PLAYWRIGHT_PREFIXES = (PLAYWRIGHT_PROFILE_PREFIX, PLAYWRIGHT_ARTIFACTS_PREFIX)
WORKSPACE_PARENT = 'firefox-reader'
OWNER_LOCK = '.owner.lock'
GRACE_AGE_SECONDS = 60 * 60
SWEEP_INTERVAL_SECONDS = 15 * 60

_state_lock = threading.RLock()
_active_lock = threading.Lock()
_active_artifacts = set()
_system_temp = None
_workspace = None
_workspace_lock_fd = None
_previous_tmpdir = None
_previous_tempdir = None


class ProcessMetadataError(Exception):
    """Process metadata needed for safe cleanup could not be read."""


def _norm_path(path):
    return os.path.abspath(os.fspath(path))


def _capture_system_temp():
    root = Path(tempfile.gettempdir())
    return Path(os.path.realpath(root))


def start_workspace(system_temp=None):
    """Create this process's workspace, lock it, and point ``TMPDIR`` at it."""
    global _system_temp, _workspace, _workspace_lock_fd, _previous_tmpdir, _previous_tempdir
    with _state_lock:
        if _workspace is not None:
            return _workspace

        root = Path(os.path.realpath(system_temp)) if system_temp is not None else _capture_system_temp()
        workspaces_root = root / WORKSPACE_PARENT
        workspaces_root.mkdir(mode=0o700, parents=True, exist_ok=True)
        workspace = Path(tempfile.mkdtemp(prefix=f'{os.getpid()}-', dir=workspaces_root))
        marker = workspace / OWNER_LOCK
        fd = os.open(marker, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BaseException:
            os.close(fd)
            shutil.rmtree(workspace, ignore_errors=True)
            raise

        _previous_tmpdir = os.environ.get('TMPDIR')
        _previous_tempdir = tempfile.tempdir
        _system_temp = root
        _workspace = workspace
        _workspace_lock_fd = fd
        os.environ['TMPDIR'] = str(workspace)
        tempfile.tempdir = str(workspace)
        return workspace


def get_workspace():
    """Return the active workspace, creating it on first use."""
    with _state_lock:
        if _workspace is None:
            return start_workspace()
        return _workspace


def acquire_artifact_dir():
    """Reserve and register an artifact directory for one browser launch."""
    workspace = get_workspace()
    path = workspace / f'{PLAYWRIGHT_ARTIFACTS_PREFIX}{secrets.token_hex(8)}'
    candidate = _norm_path(path)
    with _active_lock:
        _active_artifacts.add(candidate)
    try:
        path.mkdir(mode=0o700)
    except BaseException:
        with _active_lock:
            _active_artifacts.discard(candidate)
        raise
    return path


def release_artifact_dir(path):
    """Unregister and remove an artifact directory owned by a browser launch."""
    candidate = _norm_path(path)
    with _active_lock:
        _active_artifacts.discard(candidate)
    try:
        info = os.lstat(candidate)
    except FileNotFoundError:
        return
    except OSError as e:
        _log.warning(f'browser artifact cleanup failed for {candidate}: {e}')
        return
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        _log.warning(f'refusing to remove unsafe browser artifact path {candidate}')
        return
    try:
        shutil.rmtree(candidate)
    except FileNotFoundError:
        pass
    except Exception as e:
        _log.warning(f'browser artifact cleanup failed for {candidate}: {e}')


def _is_active_artifact(path):
    with _active_lock:
        return _norm_path(path) in _active_artifacts


def shutdown_workspace():
    """Remove this process's workspace, then release its owner lock."""
    global _system_temp, _workspace, _workspace_lock_fd, _previous_tmpdir, _previous_tempdir
    with _state_lock:
        workspace = _workspace
        fd = _workspace_lock_fd
        if workspace is None:
            return
        try:
            shutil.rmtree(workspace)
        except FileNotFoundError:
            pass
        except Exception as e:
            _log.warning(f'browser workspace cleanup failed for {workspace}: {e}')
        finally:
            if fd is not None:
                os.close(fd)
            if _previous_tempdir is None:
                tempfile.tempdir = None
            else:
                tempfile.tempdir = _previous_tempdir
            if _previous_tmpdir is None:
                os.environ.pop('TMPDIR', None)
            else:
                os.environ['TMPDIR'] = _previous_tmpdir
            with _active_lock:
                _active_artifacts.clear()
            _system_temp = None
            _workspace = None
            _workspace_lock_fd = None
            _previous_tmpdir = None
            _previous_tempdir = None


def _reap_dead_workspaces(system_temp, now, grace_age=GRACE_AGE_SECONDS):
    workspaces_root = Path(system_temp) / WORKSPACE_PARENT
    current = os.path.abspath(_workspace) if _workspace is not None else None
    try:
        entries = list(os.scandir(workspaces_root))
    except FileNotFoundError:
        return
    except OSError as e:
        _log.warning(f'browser workspace sweep failed for {workspaces_root}: {e}')
        return

    for entry in entries:
        path = os.path.abspath(entry.path)
        if current is not None and path == current:
            continue
        try:
            if entry.is_symlink() or not entry.is_dir(follow_symlinks=False):
                continue
            before = entry.stat(follow_symlinks=False)
            if not stat.S_ISDIR(before.st_mode):
                continue
            marker = os.path.join(entry.path, OWNER_LOCK)
            marker_existed = os.path.exists(marker)
            flags = os.O_RDWR | os.O_CREAT | getattr(os, 'O_NOFOLLOW', 0)
            fd = os.open(marker, flags, 0o600)
            try:
                try:
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                after = entry.stat(follow_symlinks=False)
                mtime = after.st_mtime if marker_existed else before.st_mtime
                if now - mtime <= grace_age:
                    continue
                shutil.rmtree(entry.path)
            finally:
                os.close(fd)
        except FileNotFoundError:
            continue
        except Exception as e:
            _log.warning(f'browser workspace cleanup failed for {entry.path}: {e}')


def _read_process_list():
    try:
        names = os.listdir('/proc')
    except OSError as e:
        raise ProcessMetadataError(f'cannot list /proc: {e}') from e
    processes = []
    for name in names:
        if not name.isdigit():
            continue
        pid = int(name)
        try:
            raw = Path(f'/proc/{pid}/cmdline').read_bytes()
        except (FileNotFoundError, ProcessLookupError):
            continue
        except OSError as e:
            raise ProcessMetadataError(f'cannot read cmdline for pid {pid}: {e}') from e
        tokens = tuple(part.decode(errors='replace') for part in raw.split(b'\0') if part)
        processes.append((pid, tokens))
    return processes


def _looks_like_browser(tokens):
    for token in tokens:
        lowered = token.lower()
        name = os.path.basename(lowered)
        if 'firefox' in name or 'camoufox' in name or 'camoucat' in name:
            return True
        if '/playwright/driver/' in lowered or 'playwright-core' in lowered:
            return True
    return False


def _read_fd_targets(pid):
    try:
        fds = os.listdir(f'/proc/{pid}/fd')
    except (FileNotFoundError, ProcessLookupError):
        return []
    except OSError as e:
        raise ProcessMetadataError(f'cannot list file descriptors for pid {pid}: {e}') from e
    targets = []
    for fd in fds:
        try:
            targets.append(os.readlink(f'/proc/{pid}/fd/{fd}'))
        except (FileNotFoundError, ProcessLookupError):
            continue
        except OSError as e:
            raise ProcessMetadataError(f'cannot read file descriptor for pid {pid}: {e}') from e
    return targets


def _token_matches_path(token, candidate):
    start = 0
    while True:
        index = token.find(candidate, start)
        if index == -1:
            return False
        before = token[index - 1] if index else ''
        end = index + len(candidate)
        after = token[end] if end < len(token) else ''
        if before in ('', '=', ':') and after in ('', os.sep):
            return True
        start = index + 1


def _live_process_references(path):
    """True when a live browser process references ``path`` or its metadata is unreadable."""
    candidate = _norm_path(path)
    try:
        processes = _read_process_list()
    except ProcessMetadataError as e:
        _log.debug(f'skipping browser cleanup, process metadata unavailable: {e}')
        return True
    for pid, tokens in processes:
        if any(_token_matches_path(token, candidate) for token in tokens):
            return True
        if not _looks_like_browser(tokens):
            continue
        try:
            targets = _read_fd_targets(pid)
        except ProcessMetadataError as e:
            _log.debug(f'skipping browser cleanup, process metadata unavailable for pid {pid}: {e}')
            return True
        if any(_token_matches_path(target, candidate) for target in targets):
            return True
    return False


def _read_ppid(pid):
    try:
        data = Path(f'/proc/{pid}/stat').read_text()
    except (FileNotFoundError, ProcessLookupError):
        return None
    except OSError as e:
        raise ProcessMetadataError(f'cannot read process stat for pid {pid}: {e}') from e
    end = data.rfind(')')
    if end == -1:
        raise ProcessMetadataError(f'malformed process stat for pid {pid}')
    fields = data[end + 2 :].split()
    try:
        return int(fields[1])
    except (IndexError, ValueError) as e:
        raise ProcessMetadataError(f'malformed process stat for pid {pid}') from e


def _is_descendant(pid, ancestor):
    seen = set()
    current = pid
    while current and current not in seen:
        if current == ancestor:
            return True
        seen.add(current)
        current = _read_ppid(current)
    return False


def _external_live_browser_exists():
    """True when a browser not started by this service is running, or /proc is unreadable."""
    try:
        processes = _read_process_list()
    except ProcessMetadataError as e:
        _log.debug(f'skipping legacy browser cleanup, process metadata unavailable: {e}')
        return True
    current = os.getpid()
    for pid, tokens in processes:
        if pid == current or not _looks_like_browser(tokens):
            continue
        try:
            if not _is_descendant(pid, current):
                return True
        except ProcessMetadataError as e:
            _log.debug(f'skipping legacy browser cleanup, process metadata unavailable for pid {pid}: {e}')
            return True
    return False


def _sweep_root(root, now, grace_age, process_check=None):
    if process_check is None:
        process_check = _live_process_references
    root_path = os.path.realpath(root)
    try:
        entries = list(os.scandir(root_path))
    except FileNotFoundError:
        return
    except OSError as e:
        _log.warning(f'browser temporary directory sweep failed for {root_path}: {e}')
        return

    for entry in entries:
        try:
            if not entry.name.startswith(PLAYWRIGHT_PREFIXES):
                continue
            path = os.path.abspath(entry.path)
            if os.path.dirname(path) != root_path:
                continue
            if entry.is_symlink():
                continue
            info = entry.stat(follow_symlinks=False)
            if not stat.S_ISDIR(info.st_mode):
                continue
            if now - info.st_mtime <= grace_age:
                continue
            if _is_active_artifact(path):
                continue
            if process_check(path):
                continue
            shutil.rmtree(path)
        except FileNotFoundError:
            continue
        except Exception as e:
            _log.warning(f'stale browser directory cleanup failed for {entry.path}: {e}')


def sweep_stale(now=None, grace_age=GRACE_AGE_SECONDS):
    """Remove stale browser temporary data. Failures are logged, never raised."""
    now = time.time() if now is None else now
    with _state_lock:
        system_temp = _system_temp
        workspace = _workspace
    if workspace is not None:
        _sweep_root(workspace, now, grace_age)
    if system_temp is not None:
        _reap_dead_workspaces(system_temp, now, grace_age)
        if not _external_live_browser_exists():
            _sweep_root(system_temp, now, grace_age)
