"""The test guard: no test may write in the real home folder (see ``isolated_xdg`` in conftest)."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from gi.repository import GLib

from saturn import paths
from tests import conftest


def test_home_and_xdg_point_to_the_test_folder(isolated_xdg: Path) -> None:
    assert Path.home() == isolated_xdg / "_home"
    assert paths.cache_dir() == isolated_xdg / "cache/saturn"
    # GLib keeps the folders it read first: its helpers are pointed at the test folder too.
    assert GLib.get_user_cache_dir() == str(isolated_xdg / "cache")
    assert not GLib.get_user_special_dir(GLib.UserDirectory.DIRECTORY_PICTURES).startswith(conftest.REAL_HOME + os.sep)


def test_a_write_in_the_real_home_is_refused_and_reported() -> None:
    probe = Path(conftest.REAL_HOME) / ".saturn-test-guard-probe"
    with pytest.raises(PermissionError):
        probe.write_text("x")
    with pytest.raises(PermissionError):
        (Path(conftest.REAL_HOME) / ".saturn-test-guard-dir").mkdir()
    assert not probe.exists()
    assert len(conftest.home_writes) == 2
    # Reported writes fail the test at teardown; this one expected them.
    conftest.home_writes.clear()


def test_reading_the_real_home_is_allowed() -> None:
    os.listdir(conftest.REAL_HOME)
    assert conftest.home_writes == []
