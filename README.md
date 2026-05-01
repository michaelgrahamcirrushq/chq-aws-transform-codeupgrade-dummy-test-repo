# activity-api

A simple CRUD API for activity records, built with AWS Lambda + DynamoDB + SAM.

> **Note:** This repository uses Python 3.13 and has been migrated from Python 3.8
> using the [AWS Transform](https://docs.aws.amazon.com/transform/latest/userguide/custom-get-started.html)
> `python-version-upgrade` transformation.

## Python Version

This project targets **Python 3.13** with modern language features:

| Component | Version/Feature |
|-----------|----------------|
| `template.yaml` | Runtime `python3.13` on all Lambda functions |
| `Dockerfile` | Base image `python:3.13-slim` |
| `pyproject.toml` | `requires-python = ">=3.13"`, `target-version = ["py313"]`, `python_version = "3.13"` |
| `ci.yml` | `python-version: "3.13"` in both jobs |
| `requirements.txt` | Latest versions of all dependencies |
| Source code | Modern type hints (`X | None`, `dict`, `list`), `datetime.now(timezone.utc)`, `except Exception:` |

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
