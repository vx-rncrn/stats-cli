"""Проверка конвейера."""

from statscli import Dataset, Pipeline, create_outlier_filter


def test_steps():
    step = create_outlier_filter(3)
    pipe = Pipeline([step])
    assert len(pipe) == 1 and list(pipe) == [step]


def test_copy():
    sample = Dataset([2, 5])
    new = sample(Pipeline([create_outlier_filter(3)]))
    assert list(new) == [2] and list(sample) == [2, 5]
    assert new.history() == ("outliers",)
