import json
from datetime import datetime, timedelta, timezone
from io import BytesIO
from unittest.mock import MagicMock

from conftest import load_lambda

processor = load_lambda('processor', 'data-processing/processor/lambda_function.py')

EVENT = {'Records': [{'body': json.dumps({'user_id': 'user-1'})}]}


class NoSuchKey(Exception):
    pass


def fake_s3(files):
    s3 = MagicMock()
    s3.exceptions.NoSuchKey = NoSuchKey

    def get_object(Bucket, Key):
        for day, readings in files.items():
            if f'readings_date={day}/' in Key:
                return {'Body': BytesIO(json.dumps({'readings': readings}).encode())}
        raise NoSuchKey

    s3.get_object.side_effect = get_object
    return s3


def test_local_time_offset_does_not_add_a_day(monkeypatch):
    today = datetime.now(timezone.utc).date()
    files = {}
    for days_ago in range(7, 0, -1):
        day = today - timedelta(days=days_ago)
        start = datetime(day.year, day.month, day.day) - timedelta(hours=5)
        files[day] = [
            {'timestamp': (start + timedelta(minutes=5 * i)).isoformat(), 'value': 120, 'unit': 'mg/dL'}
            for i in range(288)
        ]
    monkeypatch.setattr(processor, 's3', fake_s3(files))
    store = MagicMock()
    monkeypatch.setattr(processor, 'store_insights', store)
    monkeypatch.setattr(processor, 'fetch_previous_week_aggregates', MagicMock(return_value=None))

    processor.process_user_data('user-1')

    assert store.call_args.kwargs['days_included'] == 7
    assert store.call_args.kwargs['aggregates']['cgm_active_pct'] == 100


def test_user_without_data_is_not_queued_for_email(monkeypatch):
    monkeypatch.setattr(processor, 's3', fake_s3({}))
    queue = MagicMock()
    monkeypatch.setattr(processor, 'queue_for_email', queue)

    processor.lambda_handler(EVENT, None)

    queue.assert_not_called()
