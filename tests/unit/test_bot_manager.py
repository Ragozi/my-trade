from __future__ import annotations

from pathlib import Path

import pytest

from my_trade.api import bot_manager


def test_get_bot_status_unlinks_live_non_paper_pid(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pid_file = bot_manager.pid_path(str(tmp_path))
    pid_file.write_text("12345", encoding="utf-8")

    monkeypatch.setattr(bot_manager, "_is_paper_bot_pid", lambda pid: False)

    status = bot_manager.get_bot_status(str(tmp_path))

    assert status.running is False
    assert status.pid is None
    assert not pid_file.exists()


def test_get_bot_status_keeps_verified_paper_pid(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bot_manager.pid_path(str(tmp_path)).write_text("12345", encoding="utf-8")

    monkeypatch.setattr(bot_manager, "_is_paper_bot_pid", lambda pid: True)

    status = bot_manager.get_bot_status(str(tmp_path))

    assert status.running is True
    assert status.pid == 12345


def test_stop_all_paper_bots_does_not_kill_pid_file_mismatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    pid_file = bot_manager.pid_path(str(tmp_path))
    pid_file.write_text("12345", encoding="utf-8")
    killed: list[int] = []

    monkeypatch.setattr(bot_manager, "_enumerate_paper_bot_pids", lambda: [])
    monkeypatch.setattr(bot_manager, "_is_paper_bot_pid", lambda pid: False)
    monkeypatch.setattr(bot_manager, "_kill_pid", killed.append)

    stopped = bot_manager.stop_all_paper_bots(str(tmp_path))

    assert stopped == []
    assert killed == []
    assert not pid_file.exists()


def test_stop_all_paper_bots_kills_verified_pid_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    bot_manager.pid_path(str(tmp_path)).write_text("12345", encoding="utf-8")
    killed: list[int] = []

    monkeypatch.setattr(bot_manager, "_enumerate_paper_bot_pids", lambda: [])
    monkeypatch.setattr(bot_manager, "_is_paper_bot_pid", lambda pid: True)
    monkeypatch.setattr(bot_manager, "_kill_pid", killed.append)

    stopped = bot_manager.stop_all_paper_bots(str(tmp_path))

    assert stopped == [12345]
    assert killed == [12345]


def test_cmdline_is_paper_bot_accepts_module_or_script_path() -> None:
    assert bot_manager._cmdline_is_paper_bot("python -m scripts.paper_trade") is True
    assert bot_manager._cmdline_is_paper_bot(r"python C:\repo\scripts\paper_trade.py") is True
    assert bot_manager._cmdline_is_paper_bot("python -m http.server") is False
