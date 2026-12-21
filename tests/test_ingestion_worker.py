import json
from unittest.mock import MagicMock

from conftest import load_lambda

worker = load_lambda('ingestion_worker', 'data-ingestion/worker/lambda_function.py')


def test_refresh_persists_rotated_refresh_token(monkeypatch):
    response = MagicMock()
    response.json.return_value = {'access_token': 'new-access', 'refresh_token': 'new-refresh', 'expires_in': 7200}
    monkeypatch.setattr(worker.requests, 'post', MagicMock(return_value=response))
    dynamodb = MagicMock()
    monkeypatch.setattr(worker, 'dynamodb', dynamodb)

    worker.refresh_access_token({'user_id': 'user-1', 'refresh_token': 'old-refresh'})

    values = dynamodb.Table.return_value.update_item.call_args.kwargs['ExpressionAttributeValues']
    assert values[':refresh'] == 'new-refresh'


def test_skips_user_who_disconnected_after_being_queued(monkeypatch):
    dynamodb = MagicMock()
    dynamodb.Table.return_value.get_item.return_value = {}
    monkeypatch.setattr(worker, 'dynamodb', dynamodb)
    fetch = MagicMock()
    monkeypatch.setattr(worker, 'fetch_glucose_readings', fetch)

    worker.lambda_handler({'Records': [{'body': json.dumps({'user_id': 'user-1'})}]}, None)

    fetch.assert_not_called()
