# activity-api

A simple CRUD API for activity records, built with AWS Lambda + DynamoDB + SAM.

> **Note:** This repository targets **Python 3.13** and uses up-to-date dependencies.
> It was migrated from Python 3.8 using the [AWS Transform](https://docs.aws.amazon.com/transform/latest/userguide/custom-get-started.html)
> `python-version-upgrade` transformation.

## Technology Stack

| Component | Version |
|-----------|---------|
| Python | 3.13 |
| AWS Lambda Runtime | `python3.13` |
| boto3 | >= 1.35.0 |
| requests | >= 2.32.0 |
| pydantic | >= 2.10.0 |
| cryptography | >= 44.0.0 |
| pytest | >= 8.3.0 |
| moto | >= 5.1.0 |

## Running locally

```bash
pip install -r requirements.txt
pytest -v
```

## Deploying

```bash
sam build
sam deploy --guided
```
