"""Tests for browser temporary workspace ownership and stale cleanup."""

import fcntl
import os
import tempfile
import time
from unittest.mock import MagicMock

import pytest

from reader_web_service import browser_temp


@pytest.fixture(autouse=True)
def clean_workspace():
    browser_temp.shutdown_workspace()
    yield
    browser_temp.shutdown_workspace()


def _system_temp(tmp_path):
    root = tmp_path / 'system-tmp'
    root.mkdir()
    return root


def _workspace_dir(system_temp, name='dead-123'):
    path = system_temp / browser_temp.WORKSPACE_PARENT / name
    path.mkdir(parents=True)
    (path / browser_temp.OWNER_LOCK).write_text('')
    return path


def _age(path, seconds):
    old = time.time() - seconds
    os.utime(path, (old, old))


def test_workspace_holds_exclusive_owner_lock_and_sets_tmpdir(tmp_path):
    system_temp = _system_temp(tmp_path)

    workspace = browser_temp.start_workspace(system_temp=system_temp)

    assert workspace.parent == system_temp / browser_temp.WORKSPACE_PARENT
    assert workspace.name.startswith(f'{os.getpid()}-')
    assert os.environ['TMPDIR'] == str(workspace)
    assert tempfile.gettempdir() == str(workspace)
    marker = workspace / browser_temp.OWNER_LOCK
    assert marker.is_file()

    fd = os.open(marker, os.O_RDWR)
    try:
        with pytest.raises(BlockingIOError):
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
    finally:
        os.close(fd)


def test_locked_workspace_is_kept_and_unlocked_stale_workspace_is_reaped(tmp_path):
    system_temp = _system_temp(tmp_path)
    browser_temp.start_workspace(system_temp=system_temp)
    locked = _workspace_dir(system_temp, 'locked-1')
    unlocked = _workspace_dir(system_temp, 'unlocked-2')
    _age(locked, browser_temp.GRACE_AGE_SECONDS + 60)
    _age(unlocked, browser_temp.GRACE_AGE_SECONDS + 60)
    _age(locked / browser_temp.OWNER_LOCK, browser_temp.GRACE_AGE_SECONDS + 60)
    _age(unlocked / browser_temp.OWNER_LOCK, browser_temp.GRACE_AGE_SECONDS + 60)

    fd = os.open(locked / browser_temp.OWNER_LOCK, os.O_RDWR)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        browser_temp.sweep_stale(now=time.time() + browser_temp.GRACE_AGE_SECONDS + 120)

        assert locked.exists(), 'a locked workspace must be skipped'
        assert not unlocked.exists(), 'an old unlocked workspace must be reaped'

        os.close(fd)
        fd = None
        browser_temp.sweep_stale(now=time.time() + browser_temp.GRACE_AGE_SECONDS + 120)
        assert not locked.exists(), 'a released stale workspace must be reapable'
    finally:
        if fd is not None:
            os.close(fd)


def test_shutdown_removes_workspace_and_restores_tmpdir(tmp_path, monkeypatch):
    system_temp = _system_temp(tmp_path)
    previous = str(tmp_path / 'previous-tmp')
    monkeypatch.setenv('TMPDIR', previous)
    monkeypatch.setattr(tempfile, 'tempdir', None)

    workspace = browser_temp.start_workspace(system_temp=system_temp)
    assert workspace.exists()
    browser_temp.shutdown_workspace()

    assert not workspace.exists()
    assert os.environ['TMPDIR'] == previous
    assert tempfile.tempdir is None


def _allow_cleanup(monkeypatch):
    monkeypatch.setattr(browser_temp, '_live_process_references', lambda path: False)
    monkeypatch.setattr(browser_temp, '_external_live_browser_exists', lambda: False)


def test_documented_cleanup_defaults_match_constants():
    assert browser_temp.GRACE_AGE_SECONDS == 60 * 60
    assert browser_temp.SWEEP_INTERVAL_SECONDS == 15 * 60


def test_camoucat_binary_is_recognized_as_browser_process():
    tokens = ('/root/.cache/camoucat/browsers/official/159.0-beta.48-712e6b1c/camoucat-bin',)
    assert browser_temp._looks_like_browser(tokens)


def _stale_entry(root, name, age=browser_temp.GRACE_AGE_SECONDS + 60):
    path = root / name
    path.mkdir()
    _age(path, age)
    return path


def test_sweep_removes_stale_entries_and_keeps_recent_wrong_prefix_and_unsafe(tmp_path, monkeypatch):
    _allow_cleanup(monkeypatch)
    system_temp = _system_temp(tmp_path)
    workspace = browser_temp.start_workspace(system_temp=system_temp)
    old_age = browser_temp.GRACE_AGE_SECONDS + 60

    stale_profile = _stale_entry(workspace, 'playwright_firefoxdev_profile-old')
    stale_artifact = _stale_entry(workspace, 'playwright-artifacts-old')
    recent = workspace / 'playwright_firefoxdev_profile-recent'
    recent.mkdir()
    wrong_prefix = _stale_entry(workspace, 'playwright_firefoxdev_profil-wrong')
    plain_file = workspace / 'playwright-artifacts-file'
    plain_file.write_text('keep')
    _age(plain_file, old_age)
    outside = tmp_path / 'outside'
    outside.mkdir()
    marker = outside / 'keep'
    marker.write_text('safe')
    symlink = workspace / 'playwright_firefoxdev_profile-link'
    symlink.symlink_to(outside, target_is_directory=True)
    old = time.time() - old_age
    os.utime(symlink, (old, old), follow_symlinks=False)

    browser_temp.sweep_stale(now=time.time() + 60)

    assert not stale_profile.exists()
    assert not stale_artifact.exists()
    assert recent.exists(), 'a recent directory must be kept'
    assert wrong_prefix.exists(), 'only exact Playwright prefixes may be swept'
    assert plain_file.exists(), 'non-directory entries must be kept'
    assert symlink.is_symlink(), 'symlinks must be kept'
    assert marker.exists(), 'a symlink target outside the cleanup root must be untouched'


def test_sweep_keeps_active_artifact_directory_and_release_removes_it(tmp_path, monkeypatch):
    _allow_cleanup(monkeypatch)
    system_temp = _system_temp(tmp_path)
    workspace = browser_temp.start_workspace(system_temp=system_temp)
    active = browser_temp.acquire_artifact_dir()
    _age(active, browser_temp.GRACE_AGE_SECONDS + 60)
    stale = _stale_entry(workspace, 'playwright_firefoxdev_profile-stale')

    browser_temp.sweep_stale(now=time.time() + browser_temp.GRACE_AGE_SECONDS + 120)

    assert active.exists(), 'an active worker artifact directory must be kept'
    assert not stale.exists()
    browser_temp.release_artifact_dir(active)
    assert not active.exists(), 'releasing an artifact directory removes it'


def test_sweep_skips_entry_referenced_by_live_process(tmp_path, monkeypatch):
    _allow_cleanup(monkeypatch)
    system_temp = _system_temp(tmp_path)
    workspace = browser_temp.start_workspace(system_temp=system_temp)
    referenced = _stale_entry(workspace, 'playwright_firefoxdev_profile-live')
    free = _stale_entry(workspace, 'playwright_firefoxdev_profile-free')
    monkeypatch.setattr(browser_temp, '_live_process_references', lambda path: os.path.abspath(path) == str(referenced))

    browser_temp.sweep_stale(now=time.time() + browser_temp.GRACE_AGE_SECONDS + 120)

    assert referenced.exists(), 'a profile referenced by a live browser must be kept'
    assert not free.exists()


def test_sweep_fails_closed_when_process_metadata_is_unavailable(tmp_path, monkeypatch):
    system_temp = _system_temp(tmp_path)
    workspace = browser_temp.start_workspace(system_temp=system_temp)
    stale = _stale_entry(workspace, 'playwright_firefoxdev_profile-stale')
    legacy = _stale_entry(system_temp, 'playwright-artifacts-legacy')
    monkeypatch.setattr(
        browser_temp, '_read_process_list', MagicMock(side_effect=browser_temp.ProcessMetadataError('no /proc'))
    )

    browser_temp.sweep_stale(now=time.time() + browser_temp.GRACE_AGE_SECONDS + 120)

    assert stale.exists(), 'cleanup must fail closed when process metadata is unreadable'
    assert legacy.exists()


def test_sweep_logs_one_removal_failure_and_continues(tmp_path, monkeypatch):
    _allow_cleanup(monkeypatch)
    system_temp = _system_temp(tmp_path)
    workspace = browser_temp.start_workspace(system_temp=system_temp)
    failing = _stale_entry(workspace, 'playwright_firefoxdev_profile-failing')
    removable = _stale_entry(workspace, 'playwright_firefoxdev_profile-removable')
    real_rmtree = browser_temp.shutil.rmtree

    def rmtree(path, *args, **kwargs):
        if os.path.abspath(path) == str(failing):
            raise OSError('cannot remove')
        return real_rmtree(path, *args, **kwargs)

    log = MagicMock()
    monkeypatch.setattr(browser_temp.shutil, 'rmtree', rmtree)
    monkeypatch.setattr(browser_temp, '_log', log)

    browser_temp.sweep_stale(now=time.time() + browser_temp.GRACE_AGE_SECONDS + 120)

    assert failing.exists(), 'the failing entry is left in place'
    assert not removable.exists(), 'one removal failure must not stop the sweep'
    assert any('failing' in str(call) for call in log.warning.call_args_list)


def test_legacy_top_level_entries_are_swept_unless_external_browser_runs(tmp_path, monkeypatch):
    _allow_cleanup(monkeypatch)
    system_temp = _system_temp(tmp_path)
    browser_temp.start_workspace(system_temp=system_temp)
    legacy = _stale_entry(system_temp, 'playwright_firefoxdev_profile-legacy')

    browser_temp.sweep_stale(now=time.time() + browser_temp.GRACE_AGE_SECONDS + 120)
    assert not legacy.exists()

    legacy_blocked = _stale_entry(system_temp, 'playwright-artifacts-legacy')
    monkeypatch.setattr(browser_temp, '_external_live_browser_exists', lambda: True)
    browser_temp.sweep_stale(now=time.time() + browser_temp.GRACE_AGE_SECONDS + 120)
    assert legacy_blocked.exists(), 'legacy cleanup must skip while another browser process exists'
