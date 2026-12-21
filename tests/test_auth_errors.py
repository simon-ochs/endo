from unittest.mock import MagicMock

import pytest
from botocore.stub import Stubber
from fastapi.testclient import TestClient

from app.api.v1.endpoints import auth
from app.core.dependencies import get_db
from app.main import app

CREDENTIALS = {'email': 'a@example.com', 'password': 'Passw0rdx'}
NEW_USER = {**CREDENTIALS, 'first_name': 'Ada', 'last_name': 'Lovelace'}


@pytest.fixture
def db():
    mock = MagicMock()
    app.dependency_overrides[get_db] = lambda: mock
    yield mock
    app.dependency_overrides.clear()


@pytest.fixture
def cognito():
    with Stubber(auth.cognito_client) as stubber:
        yield stubber


client = TestClient(app)


def test_register_existing_email_is_400(db):
    db.get_by_email.return_value = {'user_id': '1'}

    response = client.post('/v1/auth/register', json=NEW_USER)

    assert response.status_code == 400


def test_register_existing_cognito_user_is_400(db, cognito):
    db.get_by_email.return_value = None
    cognito.add_client_error('sign_up', 'UsernameExistsException')

    response = client.post('/v1/auth/register', json=NEW_USER)

    assert response.status_code == 400


def test_wrong_password_is_401(db, cognito):
    cognito.add_client_error('initiate_auth', 'NotAuthorizedException')

    response = client.post('/v1/auth/login', json=CREDENTIALS)

    assert response.status_code == 401


def test_profile_requires_token(db):
    assert client.get('/v1/users/me').status_code in (401, 403)


def test_email_cannot_be_changed():
    from pydantic import ValidationError

    from app.models.api import UserUpdateRequest

    with pytest.raises(ValidationError):
        UserUpdateRequest(email='new@example.com')
