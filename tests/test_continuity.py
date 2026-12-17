import numpy as np

from redactie import continuity


def unit(*values):
    vector = np.array(values, dtype=float)
    return vector / np.linalg.norm(vector)


def test_best_match_picks_closest_above_threshold():
    old = {1: unit(1, 0), 2: unit(1, 0.1)}
    assert continuity.best_match(unit(1, 0.12), old)[0] == 2


def test_best_match_is_none_below_threshold():
    # două povești diferite, dar în aceeași zonă a spațiului (cosinus ~0,92) nu se leagă
    assert continuity.best_match(unit(1, 0.43), {1: unit(1, 0)}) is None


def test_best_match_without_candidates():
    assert continuity.best_match(unit(1, 0), {}) is None


def test_centroid_is_unit_length():
    assert abs(np.linalg.norm(continuity.centroid([[1, 0], [0, 2]])) - 1) < 1e-9
