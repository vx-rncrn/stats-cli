"""Границы и ошибки файлов."""

import pytest

from statscli import Dataset
from statscli.cli import main


@pytest.mark.parametrize("text", ["[true]", "[NaN]", "{}", '["1"]', "[null]"])
def test_invalid(text):
    with pytest.raises(ValueError):
        Dataset.from_json(text)


def test_empty():
    assert Dataset([]).result("stats")["mean"] is None


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.mark.parametrize(
    "text,out,code",
    [
        (None, "out", 1),
        ("bad", "out", 3),
        ("1", ".", 2),
        ("1", "in.txt", 2),
        ("", "out", 0),
        ("1 4", "out", 0),
    ],
)
def test_exit(folder, text, out, code):
    if text is not None:
        (folder / "in.txt").write_text(text, encoding="utf-8")
    assert main(["-i", "in.txt", "-o", out, "-m", "stats"]) == code


def test_log(folder, capsys):
    (folder / "in.txt").write_text("1 3", encoding="utf-8")
    args = ["-i", "in.txt", "-o", "out", "-m", "process", "--max", "2"]
    assert main(args) == 0
    assert "DEBUG" not in capsys.readouterr().err
    assert main(args + ["-v"]) == 0
    assert "DEBUG" in capsys.readouterr().err
    assert (folder / "out").read_text().strip() == "[1.0]"
    assert (folder / "data/app.log").read_text(encoding="utf-8").count(
        "Загружено"
    ) == 2


@pytest.mark.parametrize(
    "extra", [["--min", "5", "--max", "2"], ["--max-value", "nan"]]
)
def test_bad_limit(folder, extra):
    (folder / "in.json").write_text("[1]", encoding="utf-8")
    assert main(["-i", "in.json", "-o", "out", "-m", "stats", *extra]) == 3


def test_log_error(folder):
    (folder / "data").touch()
    assert main(["-i", "in.txt", "-o", "out", "-m", "stats"]) == 2


def test_unknown_format(tmp_path):
    path = tmp_path / "a.csv"
    path.touch()
    with pytest.raises(ValueError):
        Dataset.from_file(path)


def test_unknown_mode():
    with pytest.raises(ValueError):
        Dataset([1]).result("bad")


def test_all_steps(folder, capsys):
    (folder / "in.txt").write_text("1 2 3 100", encoding="utf-8")
    assert (
        main(
            [
                "-i",
                "in.txt",
                "-m",
                "process",
                "--min-value",
                "2",
                "--outlier-threshold",
                "5",
                "--normalize",
                "minmax",
            ]
        )
        == 0
    )
    assert capsys.readouterr().out.strip() == "[0.0, 1.0]"


def test_hardlink(folder):
    source = folder / "in.txt"
    source.write_text("12", encoding="utf-8")
    (folder / "out").hardlink_to(source)
    assert main(["-i", "in.txt", "-o", "out", "-m", "stats"]) == 2
    assert source.read_text() == "12"


def test_failed_parse_keeps_output(folder):
    source = folder / "in.json"
    target = folder / "out.json"
    source.write_text("[1,", encoding="utf-8")
    target.write_text("42", encoding="utf-8")
    assert main(["-i", str(source), "-o", str(target), "-m", "stats"]) == 3
    assert target.read_text() == "42"


def test_invalid_cli_choice():
    with pytest.raises(SystemExit) as exc:
        main(["-i", "a.txt", "-m", "wrong"])
    assert exc.value.code == 2
