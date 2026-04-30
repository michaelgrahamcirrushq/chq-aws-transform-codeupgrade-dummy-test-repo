# activity-api

A simple CRUD API for activity records, built with AWS Lambda + DynamoDB + SAM.

> **Note:** This repository is intentionally using outdated Python versions and
> dependencies. It is a test target for the [AWS Transform](https://docs.aws.amazon.com/transform/latest/userguide/custom-get-started.html)
> `python-version-upgrade` transformation.

## What's deliberately outdated

| File | What's outdated |
|------|----------------|
| `template.yaml` | Runtime `python3.8` on all Lambda functions |
| `Dockerfile` | Base image `python:3.8-slim` |
| `.python-version` | Pinned to `3.8.18` |
| `pyproject.toml` | `requires-python = ">=3.8"`, `target-version = ["py38"]`, `python_version = "3.8"` |
| `.github/workflows/ci.yml` | `python-version: "3.8"` in both jobs |
| `requirements.txt` | `boto3==1.26.137`, `pydantic==1.10.7`, `requests==2.28.2`, and others |
| `lambda_functions/utils.py` | `datetime.utcnow()`, bare `except:`, `%`-style formatting, `Dict`/`List` from `typing` |
| `lambda_functions/models.py` | `Optional[X]` instead of `X \| None`, `Union[X,Y]`, `List[X]`/`Dict[X,Y]`, no `slots=True` on dataclasses |
| `lambda_functions/activity_api.py` | `elif` dispatch chain instead of `match/case`, `utcnow()` |

## Running locally

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## Deploying

```bash
sam build
sam deploy --guided
```
