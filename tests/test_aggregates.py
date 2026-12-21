from datetime import datetime

from glucose_utils import calculate_aggregates
from models import GlucoseReading


def readings(*values):
    return [GlucoseReading(datetime(2026, 1, 1), value) for value in values]


def test_range_boundaries():
    result = calculate_aggregates(readings(53, 54, 69, 70, 180, 181, 250, 251), num_days=1)

    assert result['very_low_pct'] == 12.5
    assert result['low_pct'] == 25
    assert result['target_pct'] == 25
    assert result['high_pct'] == 25
    assert result['very_high_pct'] == 12.5


def test_cgm_active_is_relative_to_288_readings_per_day():
    result = calculate_aggregates(readings(*[120] * 288), num_days=2)

    assert result['cgm_active_pct'] == 50


def test_no_readings():
    assert calculate_aggregates([], num_days=7) is None
