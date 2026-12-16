from pathlib import Path

from trading_engine.cli import main


def test_inverted_fetch_range_is_clean_error(binance_asset, capsys):
    assert main(["fetch", binance_asset, "--start", "2025-01-02", "--end", "2025-01-01"]) == 1
    assert "before start" in capsys.readouterr().err


def test_check_data_without_data(binance_asset, capsys):
    assert main(["check-data", binance_asset, "--stream", "trades"]) == 0
    assert f"no data for {binance_asset}" in capsys.readouterr().out


def test_assets_command_without_assets(capsys):
    assert main(["assets"]) == 0
    assert "no assets declared" in capsys.readouterr().out


def test_root_command_prints_the_plugin_root(isolated_env, capsys):
    assert main(["root"]) == 0
    printed = capsys.readouterr().out.strip()
    assert (Path(printed) / "engine" / "pyproject.toml").is_file()


def test_record_requires_symbols(capsys):
    import pytest

    with pytest.raises(SystemExit):
        main(["record"])


def test_pending_commands_exit_with_code_2(capsys):
    assert main(["compare", "some/path"]) == 2
    assert "pending" in capsys.readouterr().err


def test_test_command_runs_the_experiment_tests_and_returns_their_status(tmp_path):
    passing, failing = tmp_path / "passing", tmp_path / "failing"
    passing.mkdir()
    failing.mkdir()
    (passing / "test_strategy.py").write_text("def test_ok():\n    assert True\n", encoding="utf-8")
    (failing / "test_strategy.py").write_text("def test_broken():\n    assert False\n", encoding="utf-8")
    assert main(["test", str(passing)]) == 0
    assert main(["test", str(failing)]) == 1
    assert not (passing / "__pycache__").exists() and not (passing / ".pytest_cache").exists()


def test_test_command_without_tests_is_a_clean_error(tmp_path, capsys):
    assert main(["test", str(tmp_path)]) == 1
    assert "test_strategy.py" in capsys.readouterr().err


def test_runner_imports():
    import trading_engine.runner  # noqa: F401
