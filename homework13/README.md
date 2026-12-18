# ДЗ 13: CI/CD — автоматические проверки кода через GitHub Actions

## Архитектура решения

В проекте настроен GitHub Actions пайплайн (`.github/workflows/ci.yml`), который состоит из двух стадий (Jobs):

1. **Lint & Typecheck** — проверяет стиль кода (Ruff), форматирование и статические типы (Ty).
2. **Test** — запускает unit-тесты через Pytest и считает покрытие кода (Coverage).

Вторая стадия зависит от первой (`needs: lint-and-typecheck`): если код не проходит линтер, тесты даже не начнут запускаться, что экономит время.

## Конфигурация пайплайна

```yaml
name: MLOps CI

"on":
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]

jobs:
  lint-and-typecheck:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
      - run: uv python install 3.12
      - run: uv sync
      - run: uv run ruff check .
      - run: uv run ruff format --check .
      - run: uv run ty check src

  test:
    needs: lint-and-typecheck
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v6
      - run: uv python install 3.12
      - run: uv sync
      - run: uv run pytest --cov=src --cov-report=term-missing