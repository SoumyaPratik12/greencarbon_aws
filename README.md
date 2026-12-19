# GreenShift

GreenShift is a carbon-aware workload planning platform. It compares eligible AWS regions using a weighted score (60% carbon intensity, 40% estimated cost) and enforces region and data-residency constraints before recommending a target.

## Current implementation

- FastAPI backend with workload create, list, retrieve, delete and optimize endpoints.
- React + Vite dashboard for workload submission and ranked region recommendations.
- DynamoDB repository when `DYNAMODB_TABLE_NAME` is configured; process-local demo storage otherwise.
- Carbon intensity provider currently uses clearly labelled simulated demo values. It is not a live Electricity Maps integration.
- Energy and CO2e are engineering estimates based on a configurable vCPU power assumption, not metered AWS consumption.
- Regional cost values are supplied by the user; live AWS pricing is not yet integrated.
- Optimization is decision support only. It does not launch AWS Batch jobs.

## Architecture

- Primary AWS region: `ap-south-1` (Mumbai).
- Candidate regions: `ap-south-1` and `ap-southeast-1` (Singapore), subject to residency, service and data-access constraints.
- Backend: FastAPI, Pydantic, boto3, DynamoDB.
- Frontend: React 19 and Vite.
- Lambda adapter: Mangum.
- CI: GitHub Actions backend tests and frontend lint/build.

## Google Cloud Shell setup

```bash
git clone https://github.com/SoumyaPratik12/greencarbon_aws.git
cd greencarbon_aws
git checkout feature/greenshift-platform-build
./setup.sh
```

Run backend tests and API:

```bash
cd backend
.venv/bin/python -m pytest tests -v
.venv/bin/python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

In a second terminal:

```bash
cd frontend
npm run dev -- --host 0.0.0.0
```

Use Cloud Shell Web Preview on port 5173 for the dashboard and port 8000 for the API. API docs are at `/docs`.

## DynamoDB

Create a DynamoDB table named `greenshift-workloads` in `ap-south-1` with partition key `workload_id` (String), then configure:

```bash
export AWS_REGION=ap-south-1
export DYNAMODB_TABLE_NAME=greenshift-workloads
```

Use an IAM identity with least-privilege access to that table. Do not commit credentials or put access keys in source files.

## Explicit production gaps

Before production use, add and verify: live Electricity Maps API integration and freshness checks; AWS pricing/transfer-cost calculation; persistent query pagination; workload execution adapters (AWS Batch/Fargate), approval and idempotency controls; EventBridge/Step Functions orchestration; S3/CloudFront hosting; API authentication/authorization; Terraform modules and deployment pipelines; alarms, budgets, retention and security testing. The current demo must not be represented as executing workloads or measuring actual emissions.
