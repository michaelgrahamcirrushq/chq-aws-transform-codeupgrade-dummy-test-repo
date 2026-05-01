# activity-api

A simple CRUD API for activity records, built with AWS Lambda + DynamoDB + SAM.

> **Note:** This repository targets Python 3.13 with up-to-date dependencies.

## Python Version

This project requires **Python 3.13** or later.

| File | Configuration |
|------|--------------|
| `template.yaml` | Runtime `python3.13` on all Lambda functions |
| `Dockerfile` | Base image `python:3.13-slim` |
| `.python-version` | Pinned to `3.13` |
| `pyproject.toml` | `requires-python = ">=3.13"`, `target-version = ["py313"]`, `python_version = "3.13"` |
| `.github/workflows/ci.yml` | `python-version: "3.13"` in both jobs |
| `requirements.txt` | Updated dependency versions compatible with Python 3.13 |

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
