"""Проверки замыканий."""

import pytest

from statscli import (
    create_normalizer,
    create_outlier_filter,
    create_pipeline,
    create_range_filter,
)


def test_inclusive():
    assert create_range_filter(1, 2)([0, 1, 2, 3]) == [1, 2]


def test_independent():
    a, b = create_range_filter(1, None), create_range_filter(3, None)
    assert a([2]) == [2] and b([2]) == []


def test_threshold():
    assert create_outlier_filter(2)([-3, -2, 0, 2, 3]) == [-2, 0, 2]


def test_pipeline_order():
    run = create_pipeline(
        transforms=[create_outlier_filter(4), create_normalizer("minmax")]
    )
    assert run([2, 3, 4, 50]) == [0, 0.5, 1]


def test_zscore():
    assert create_normalizer("zscore")([2, 4]) == [-1, 1]


@pytest.mark.parametrize("method", ["minmax", "zscore"])
def test_constant(method):
    normalize = create_normalizer(method)
    assert normalize([]) == []
    assert normalize([3, 3]) == [0, 0]


@pytest.mark.parametrize("threshold", [-1, float("inf"), float("nan")])
def test_bad_threshold(threshold):
    with pytest.raises(ValueError):
        create_outlier_filter(threshold)


def test_method():
    with pytest.raises(ValueError):
        create_normalizer("unknown")


def test_extreme_range():
    with pytest.raises(ValueError):
        create_normalizer("minmax")([-1e308, 1e308])
