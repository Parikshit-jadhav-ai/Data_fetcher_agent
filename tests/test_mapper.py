from src.mapper import compute_metric, _matches
from src.exceptions import MappingError
import pytest


ROWS = [
    {"id": 1, "type": "A", "amount": 100, "status": "ACTIVE"},
    {"id": 2, "type": "B", "amount": 250, "status": "ACTIVE"},
    {"id": 3, "type": "A", "amount": 50,  "status": "DORMANT"},
    {"id": 4, "type": "C", "amount": 0,   "status": "ACTIVE"},
]


def test_filter_simple_value():
    assert _matches({"x": 1}, {"x": 1}) is True
    assert _matches({"x": 1}, {"x": 2}) is False


def test_filter_list_value():
    assert _matches({"t": "A"}, {"t": ["A", "B"]}) is True
    assert _matches({"t": "Z"}, {"t": ["A", "B"]}) is False


def test_sum_with_filter():
    spec = {"field": "amount", "filter": {"status": "ACTIVE"}, "aggregate": "sum"}
    assert compute_metric(ROWS, spec) == 350


def test_count_with_list_filter():
    spec = {"field": "id", "filter": {"type": ["A", "B"]}, "aggregate": "count"}
    assert compute_metric(ROWS, spec) == 3


def test_avg_min_max():
    base = {"field": "amount", "filter": {"status": "ACTIVE"}}
    assert compute_metric(ROWS, {**base, "aggregate": "avg"}) == round(350 / 3, 2)
    assert compute_metric(ROWS, {**base, "aggregate": "min"}) == 0
    assert compute_metric(ROWS, {**base, "aggregate": "max"}) == 250


def test_empty_after_filter_returns_zero():
    spec = {"field": "amount", "filter": {"status": "NOPE"}, "aggregate": "sum"}
    assert compute_metric(ROWS, spec) == 0


def test_unknown_aggregate_raises():
    with pytest.raises(MappingError):
        compute_metric(ROWS, {"field": "amount", "aggregate": "median"})
