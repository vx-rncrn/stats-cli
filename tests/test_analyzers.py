"""Проверка расчётов."""

import pytest

from statscli import Dataset


@pytest.fixture
def sample():
    return Dataset.from_string("1 2\n3 4")


def test_json():
    assert list(Dataset.from_json("[1,2]")) == [1, 2]


def test_text(sample):
    assert list(sample) == [1, 2, 3, 4]


def test_stats(sample):
    assert sample.result("stats") == dict(
        count=4,
        minimum=1,
        maximum=4,
        mean=2.5,
        median=2.5,
        range=3,
        variance=1.25,
        stddev=1.25**0.5,
    )


def test_median(sample):
    assert sample.result("analyze")["median"] == 2.5


def test_stddev():
    assert Dataset([1, 3]).result("analyze")["stddev"] == 1


def test_size(sample):
    assert str(sample) == "Чисел: 4"


def test_index(sample):
    assert sample[-1] == 4 and sample[1:3] == (2, 3)
    with pytest.raises(IndexError):
        _ = sample[4]


def test_single():
    result = Dataset([5]).result("stats")
    assert result["variance"] == result["stddev"] == result["range"] == 0


def test_file_as_string(tmp_path):
    path = tmp_path / "числа.txt"
    path.write_text("-1.5\n2e1", encoding="utf-8-sig")
    assert list(Dataset.from_file(str(path))) == [-1.5, 20]


def test_variance_underflow():
    with pytest.raises(ValueError):
        Dataset([0, 1e-200]).result("stats")
