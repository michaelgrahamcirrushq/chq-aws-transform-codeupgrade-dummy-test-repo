# activity-api

A simple CRUD API for activity records, built with AWS Lambda + DynamoDB + SAM.

> **Note:** This repository has been migrated to Python 3.13 using the
> [AWS Transform](https://docs.aws.amazon.com/transform/latest/userguide/custom-get-started.html)
> `python-version-upgrade` transformation.

## Python Version

This project requires **Python 3.13** or later.

## What was updated during migration

| File | What was updated |
|------|-----------------|
| `template.yaml` | Runtime updated to `python3.13` on all Lambda functions |
| `Dockerfile` | Base image updated to `python:3.13-slim` |
| `pyproject.toml` | `requires-python = ">=3.13"`, `target-version = ["py313"]`, `python_version = "3.13"` |
| `ci.yml` | `python-version: "3.13"` in both jobs |
| `requirements.txt` | Updated all dependencies to Python 3.13-compatible versions |
| `lambda_functions/utils.py` | Replaced `datetime.utcnow()`, fixed bare `except:`, modernized type hints |
| `lambda_functions/models.py` | Updated to `X | None`, `list[X]`/`dict[X,Y]`, added `slots=True` on dataclasses |
| `lambda_functions/activity_api.py` | Replaced `utcnow()`, modernized type hints |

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
