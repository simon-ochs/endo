import importlib.util
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Lambda modules and app settings read the environment at import time
os.environ.update({
    'AWS_DEFAULT_REGION': 'us-east-1',
    'AWS_REGION': 'us-east-1',
    'AWS_ACCESS_KEY_ID': 'testing',
    'AWS_SECRET_ACCESS_KEY': 'testing',
    'COGNITO_USER_POOL_ID': 'us-east-1_test',
    'COGNITO_CLIENT_ID': 'test-client',
    'COGNITO_CLIENT_SECRET': 'test-secret',
    'LOG_LEVEL': 'INFO',
    'DEXCOM_API_BASE_URL': 'https://dexcom.test',
    'DEXCOM_CLIENT_ID': 'test-client',
    'DEXCOM_CLIENT_SECRET': 'test-secret',
    'DEXCOM_CREDENTIALS_TABLE': 'credentials',
    'GLUCOSE_INSIGHTS_TABLE': 'insights',
    'S3_BUCKET_NAME': 'bucket',
})


def load_lambda(name, path):
    """Import a lambda_function.py under a unique module name."""
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module
