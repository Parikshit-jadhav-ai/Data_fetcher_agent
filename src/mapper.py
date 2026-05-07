"""
Turns raw rows from a source into the metric values a regulator asked for.

The mapping spec looks like:

    metric_name:
      source: <logical source name>
      field:  <column to aggregate>
      filter: { col: value, col2: [val, val] }   # optional
      aggregate: sum | count | avg | min | max
"""
from .exceptions import MappingError
from .logger import get_logger

log = get_logger("mapper")

_AGGS = {"sum", "count", "avg", "min", "max"}


def _matches(row, flt):
    if not flt:
        return True
    for col, expected in flt.items():
        actual = row.get(col)
        if isinstance(expected, list):
            if actual not in expected:
                return False
        else:
            if actual != expected:
                return False
    return True


def _aggregate(values, how):
    if how == "count":
        return len(values)
    nums = [v for v in values if isinstance(v, (int, float))]
    if not nums:
        return 0
    if how == "sum":
        return round(sum(nums), 2)
    if how == "avg":
        return round(sum(nums) / len(nums), 2)
    if how == "min":
        return min(nums)
    if how == "max":
        return max(nums)
    raise MappingError(f"unsupported aggregate: {how}")


def compute_metric(rows, spec):
    how = spec.get("aggregate", "sum")
    if how not in _AGGS:
        raise MappingError(f"unknown aggregate {how!r}")

    field = spec["field"]
    flt = spec.get("filter")

    picked = [r.get(field) for r in rows if _matches(r, flt)]
    result = _aggregate(picked, how)
    log.debug("metric -> field=%s filter=%s agg=%s rows=%d => %s",
              field, flt, how, len(picked), result)
    return result
