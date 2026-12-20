"""Сохранение свойств функций."""

import pytest

from statscli import count_calls, log_calls, measure_time


def add(x, y):
    """Сумма."""
    return x + y


@pytest.mark.parametrize("decorator", [log_calls, count_calls, measure_time])
def test_wraps(decorator):
    wrapped = decorator(add)
    assert wrapped.__name__ == "add"
    assert wrapped.__doc__ == add.__doc__
    assert wrapped(1, y=4) == 5


def test_count():
    wrapped = count_calls(add)
    wrapped(1, 2)
    wrapped(2, 3)
    assert wrapped.calls == 2
