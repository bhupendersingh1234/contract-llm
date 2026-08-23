# AI Resume Reviewer — Contract Layer

Typed, validated request/response and LLM-output contracts for an AI resume
review service, built with [Pydantic](https://docs.pydantic.dev/) v2.

This repo currently holds the **schema and settings layer** — the API and
LLM I/O are modeled and tested in isolation, with no network calls and no
server required to verify correctness.

## Contents

- [`schemas.py`](schemas.py) — request/response models, structured LLM output
  (`ResumeReview`), token usage/cost accounting, and a discriminated union
  for agent event streams.
- [`settings.py`](settings.py) — typed application configuration loaded from
  environment variables via `pydantic-settings`.
- [`test_schemas.py`](test_schemas.py) — contract tests covering validation
  rules for both API input and LLM output.
- [`Dockerfile`](Dockerfile) / [`docker-compose.yml`](docker-compose.yml) —
  container setup for running the service (expects an `app/` package with a
  FastAPI `app` instance).
- [`.env.example`](.env.example) — template for local configuration.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env   # fill in APP_OPENAI_API_KEY
```

## Running the tests

```bash
pytest test_schemas.py
```

## Configuration

Settings are read from environment variables prefixed with `APP_` (see
[`.env.example`](.env.example)):

| Variable              | Default        | Description                          |
|------------------------|----------------|---------------------------------------|
| `APP_OPENAI_API_KEY`   | —              | required, kept as a `SecretStr`       |
| `APP_DEFAULT_MODEL`    | `gpt-4o-mini`  | model used for reviews                |
| `APP_MAX_RETRIES`      | `2`            | retries on invalid/failed LLM output  |
| `APP_MAX_CONCURRENCY`  | `4`            | max concurrent requests               |
| `APP_LOG_LEVEL`        | `info`         | `debug` \| `info` \| `warning` \| `error` |
| `APP_DEBUG`            | `false`        | enable debug mode                     |
