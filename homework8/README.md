# ДЗ 8: Docker — контейнеризация тренировки и инференса

## Что сделано

Собраны два Docker-образа:
- `mlops-train:1.0` — тренерский образ на базе `python:3.12-slim` с `uv`, содержит весь проект и зависимости (scikit-learn, mlflow, dvc и др.). Запускает DVC-пайплайн.
- `mlops-serve:1.0` — сервисный образ, содержит только `onnxruntime` и `fastapi` + `uvicorn`. Модель не запекается в образ, а монтируется через том `data:/app/data:ro`.

Размер сервисного образа значительно меньше тренерского, так как в него не входят тяжёлые зависимости для обучения.

## Как собрать

```bash
docker build -f docker/Dockerfile.train -t mlops-train:1.0 .
docker build -f docker/Dockerfile.serve -t mlops-serve:1.0 .
```

## Контейнер и виртуальная машина

Контейнер изолирует процесс средствами ядра Linux через неймспейсы: PID (свои номера процессов), NET (своя сеть и порты), MOUNT (своя файловая система), USER (свои пользователи). Ядро при этом остаётся общим с хостом, поэтому запуск занимает секунды, а не минуты.

## Почему два образа

| Образ | Базовый слой | Зависимости | Назначение |
| --- | --- | --- | --- |
| mlops-train | python:3.12-slim | uv, dvc, mlflow, scikit-learn, pandas | обучение и пайплайн |
| mlops-serve | python:3.12-slim | uv, fastapi, uvicorn, onnxruntime | инференс |

Тренировка требует scikit-learn и pandas, но сервису нужен только onnxruntime — он читает `model onnx` из ДЗ 7 и не тянет sklearn. Поэтому сервисный образ легче, стартует быстрее и не содержит код обучения.

## Кэш слоёв

Docker собирает образ слоями и кэширует каждый слой отдельно.
Слой пересобирается только если изменились его входные данные или
что-то выше по списку. Поэтому в Dockerfile сначала копируются
стабильные файлы, а часто меняющийся код — в конце:

    COPY pyproject.toml uv.lock ./
    RUN uv sync --frozen
    COPY . .

При правке `serve.py` пересобирается только последний слой,
`uv sync` (самый долгий шаг) берётся из кэша.

## Как запустить сервис

Модель `data/model.onnx` (получена на этапе ДЗ 7) монтируется в контейнер только для чтения:

```powershell
docker run -d --name mlops-serve -p 8000:8000 -v "${PWD}/data:/app/data:ro" mlops-serve:1.0
```
## Доказательство: сервисный образ не содержит sklearn

```powershell
docker exec mlops-serve uv run python -c "import sklearn"
# ModuleNotFoundError: No module named 'sklearn'
```

## Проверка

# Health check
Invoke-RestMethod -Uri http://localhost:8000/health
# {"status":"ok","model":"data/model.onnx"}

# Предсказание (атомные номера 1, 6, 8)
Invoke-RestMethod -Uri http://localhost:8000/predict -Method Post -ContentType "application/json" -Body '{"features": [[1.0], [6.0], [8.0]]}'
# predictions: {-3.54, 9.39, 14.57}

## Остановка

docker stop mlops-serve
docker rm mlops-serve