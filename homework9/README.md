# ДЗ 9: Docker Compose — оркестрация контейнеров

В проекте два сервиса:

1. **mlflow** — сервер MLflow для трекинга экспериментов и хранения моделей в реестре. Собирается из `docker/Dockerfile.mlflow`, слушает порт 5000. Данные хранятся в именованном томе `mlflow_data`, чтобы не терялись между перезапусками.

2. **serve** — сервис инференса на FastAPI + ONNX Runtime.
   Собирается из `docker/Dockerfile.serve`, слушает порт 8000. Модель `data/model.onnx` монтируется через том только для чтения (`:ro`), а не запекается в образ (принцип из ДЗ 8).

Сервис `serve` зависит от `mlflow` (условие `service_healthy`): он не стартует, пока MLflow не пройдёт healthcheck. Это гарантирует, что при необходимости сервис инференса сможет обратиться к реестру моделей.

## Команды для запуска

```bash
# Запустить все сервисы
docker compose up -d --build
```

# Посмотреть статус
docker compose ps

# Посмотреть логи
docker compose logs -f

# Остановить
docker compose down

## Проверка

# Health check MLflow
Invoke-RestMethod -Uri http://localhost:5000/

# Health check сервиса инференса
Invoke-RestMethod -Uri http://localhost:8000/health
# {"status":"ok","model":"/app/data/model.onnx"}

# Предсказание (атомные номера 1, 6, 8)
Invoke-RestMethod -Uri http://localhost:8000/predict -Method Post -ContentType "application/json" -Body '{"features": [[1.0], [6.0], [8.0]]}'
# predictions: {-3.54, 9.39, 14.57}