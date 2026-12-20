"""Тесты замыканий."""

from statscli import (
    create_max_filter,
    create_min_filter,
    create_pipeline,
    create_scale,
)


def test_min():
    assert create_min_filter(2)([1, 2, 3]) == [2, 3]


def test_max():
    assert create_max_filter(2)([1, 2, 3]) == [1, 2]


def test_scale():
    assert create_scale(-1)([3]) == [-3]


def test_independent():
    a, b = create_min_filter(1), create_min_filter(3)
    assert a([2]) == [2] and b([2]) == []


def test_order():
    assert create_pipeline([create_scale(2), create_max_filter(3)])(
        [1, 2]
    ) == [2]
