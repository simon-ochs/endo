# Deployment Guide

Full AWS deployment for dev and prod environments using Lambda (free tier eligible).

## Prerequisites

- AWS account with credentials configured (`aws configure`)
- AWS CLI, Terraform >= 1.0, Python 3.11+ with pip, Node 20+, zip
- [Dexcom developer](https://developer.dexcom.com) app (client ID and secret)

## Deploy Infrastructure

**1. Package Lambda code** (all three are required by Terraform)

```bash
./scripts/package-lambda.sh             # API
./shared/build-layer.sh                 # shared models and adapters
./data-ingestion/layer/build-layer.sh   # requests
```

**2. First apply**

```bash
cd terraform
cp dev.tfvars.example dev.tfvars   # fill in Dexcom credentials and sender_email
terraform init
terraform apply -var-file="dev.tfvars"
```

S3 bucket names are global, so change `project_name` if `endo` is taken.

**3. Second apply with real URLs**

Replace the URL placeholders in `dev.tfvars` using `terraform output cloudfront_url` and `terraform output api_url`, then apply again. Register the same `dexcom_redirect_uri` in your Dexcom app.

**4. Verify the SES sender**

Click the verification link AWS emails to `sender_email`. In SES sandbox mode, recipient addresses must be verified too:

```bash
aws ses verify-email-identity --email-address recipient@example.com --region us-east-1
```

## Deploy Frontend

```bash
cd ui && npm ci && cd ..
./scripts/deploy-ui.sh
```

This builds the app with the API URL, syncs it to S3 and invalidates CloudFront. The first distribution can take 10-15 minutes.

## Cleanup

```bash
cd terraform
terraform destroy -var-file="dev.tfvars"
```

S3 buckets must be emptied before they can be destroyed.
