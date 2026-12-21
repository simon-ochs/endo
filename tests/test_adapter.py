import pytest

from adapters import DexcomAdapter


def normalize(raw_readings):
    return DexcomAdapter().normalize_dataset('user-1', '2026-01-01', '2026-01-02T06:00:00', raw_readings)


def test_uses_display_time_and_skips_bad_readings():
    dataset = normalize([
        {'displayTime': '2026-01-01T08:00:00', 'value': 120},
        {'displayTime': '2026-01-01T08:05:00', 'value': None},
        {'value': 130},
    ])

    assert [(r.timestamp_local, r.value) for r in dataset.readings] == [('2026-01-01T08:00:00', 120.0)]


def test_raises_when_nothing_is_usable():
    with pytest.raises(ValueError):
        normalize([{'value': 130}])
