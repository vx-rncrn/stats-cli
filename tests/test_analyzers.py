"""Проверка расчётов."""

import pytest

from statscli import Sample


@pytest.fixture
def sample():
    return Sample.from_text("1 2\n3 4")


def test_json():
    assert list(Sample.from_json("[1,2]")) == [1, 2]


def test_text(sample):
    assert list(sample) == [1, 2, 3, 4]


def test_stats(sample):
    assert sample.result("stats") == dict(
        count=4, minimum=1, maximum=4, mean=2.5
    )


def test_median(sample):
    assert sample.result("analyze")["median"] == 2.5


def test_stddev():
    assert Sample([1, 3]).result("analyze")["stddev"] == 1


def test_size(sample):
    assert str(sample) == "Чисел: 4"
