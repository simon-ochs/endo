# Endo

A proactive type 1 diabetes assistant.

The average diabetic sees their endocrinologist only 1-2 times a year. Endo aims to fill that gap with a weekly email summarizing your recent glucose data and how it changed from the week before.

## Architecture

![Architecture Diagram](./assets/architecture-diagram.png)

- **UI** (`ui/`) - React + TypeScript SPA on S3/CloudFront
- **API** (`user-management-api/`) - FastAPI on Lambda behind API Gateway; Cognito auth and Dexcom OAuth
- **Ingestion** (`data-ingestion/`) - Daily at 06:00 UTC: coordinator → SQS → worker, which saves normalized readings to S3
- **Processing** (`data-processing/`) - Sundays at 12:00 UTC: coordinator → SQS → processor, which stores weekly metrics in DynamoDB
- **Email** (`email-service/`) - SQS-triggered Lambda that sends the report via SES
- **Shared** (`shared/`) - Glucose data models and CGM adapters, packaged as a Lambda layer
- **Infrastructure** (`terraform/`) - All AWS resources

Each SQS queue has a dead-letter queue.

## Tests

Requires Python 3.11+.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

## Local development

Both options use AWS resources from a [deployed stack](DEPLOYMENT.md).

UI against the deployed API (http://localhost:3000, `dev` only):

```bash
cd ui
npm ci
REACT_APP_API_URL=$(terraform -chdir=../terraform output -raw api_url) npm start
```

To run the API locally instead (with the test venv active):

```bash
pip install uvicorn
export COGNITO_USER_POOL_ID=$(terraform -chdir=terraform output -raw cognito_user_pool_id)
export COGNITO_CLIENT_ID=$(terraform -chdir=terraform output -raw cognito_client_id)
export COGNITO_CLIENT_SECRET=$(terraform -chdir=terraform output -raw cognito_client_secret)
cd user-management-api
uvicorn app.main:app --reload --port 8000
```

Then start the UI with `REACT_APP_API_URL=http://localhost:8000`. Table names default to the `endo-*-dev` stack. Connecting Dexcom locally also needs the `DEXCOM_*` variables in `app/core/config.py`.

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md).
