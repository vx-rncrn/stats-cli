"""Проверка конвейера."""

from statscli import Pipeline, Sample, create_scale


def test_steps():
    step = create_scale(3)
    pipe = Pipeline([step])
    assert len(pipe) == 1 and list(pipe) == [step]


def test_copy():
    sample = Sample([2])
    new = sample(Pipeline([create_scale(3)]))
    assert list(new) == [6] and list(sample) == [2]
    assert new.history() == ("scale",)
