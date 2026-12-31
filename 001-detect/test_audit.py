import pytest

from audit_example import estimate


def test_traffic_weighted_audit():
    rate, error = estimate([(1000, 100, 30), (9000, 300, 6)])
    assert rate == pytest.approx(0.048)
    assert error == pytest.approx(0.0083915433)


def test_census_has_no_sampling_error():
    assert estimate([(20, 20, 5)]) == (0.25, 0.0)
