"""Tests for paper bot process management."""

from __future__ import annotations

from my_trade.api import bot_manager


def test_stop_bot_hunts_orphan_runner_when_pid_file_missing(
    tmp_path, monkeypatch
) -> None:
    killed: list[int] = []

    monkeypatch.setattr(bot_manager, "_enumerate_paper_bot_pids", lambda: [12345])
    monkeypatch.setattr(bot_manager, "_kill_pid", lambda pid: killed.append(pid))

    ok, message = bot_manager.stop_bot(str(tmp_path))

    assert ok is True
    assert killed == [12345]
    assert message == "Bot stopped (pid 12345)"


def test_stop_bot_reports_not_running_when_no_pid_or_orphan(
    tmp_path, monkeypatch
) -> None:
    monkeypatch.setattr(bot_manager, "_enumerate_paper_bot_pids", lambda: [])

    ok, message = bot_manager.stop_bot(str(tmp_path))

    assert ok is True
    assert message == "Bot was not running"
