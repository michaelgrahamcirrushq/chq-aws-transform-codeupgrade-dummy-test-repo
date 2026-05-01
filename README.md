# activity-api

A simple CRUD API for activity records, built with AWS Lambda + DynamoDB + SAM.

> **Note:** This repository has been upgraded to Python 3.13 and updated
> dependencies using the [AWS Transform](https://docs.aws.amazon.com/transform/latest/userguide/custom-get-started.html)
> `python-version-upgrade` transformation.

## Python Version

This project requires **Python 3.13** or later.

## Project Structure

| File | Description |
|------|-------------|
| `template.yaml` | Runtime `python3.13` on all Lambda functions |
| `Dockerfile` | Base image `python:3.13-slim` |
| `pyproject.toml` | `requires-python = ">=3.13"`, `target-version = ["py313"]`, `python_version = "3.13"` |
| `ci.yml` | `python-version: "3.13"` in both jobs |
| `requirements.txt` | Updated dependencies compatible with Python 3.13 |
| `lambda_functions/utils.py` | Timezone-aware datetime, modern type hints |
| `lambda_functions/models.py` | Modern type hints (`X | None`, `list[X]`, `dict[X,Y]`) |
| `lambda_functions/activity_api.py` | Updated for Python 3.13 compatibility |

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
