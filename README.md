# Репозиторий домашних заданий по курсу MLOps

Репозиторий домашних заданий по курсу MLOps (ИТМО, 2026).

## Структура

- **ДЗ 1**: Инициализация проекта (uv, ruff, ty) — `src/chemistry_hw1/`
- **ДЗ 2**: Git-ветки и Pull Requests — история коммитов (ветки удалены)
- **ДЗ 3**: DVC (версионирование данных) — `dvc_homework/`, `dvc.yaml`
- **ДЗ 4**: Тестирование (pytest) — `tests/`, `process.py`
- **ДЗ 5**: MLflow (трекинг экспериментов) — `train.py`, `data/ml_dataset.csv`
- **ДЗ 6**: DVC Experiments и профилирование — `homework6/`
- **ДЗ 7**: Model Registry, ONNX и Parity Check — `homework7/`, `export_onnx.py`
- **ДЗ 8**: Docker — два образа (train + serve), модель через том — `homework8/`, `docker/`, `serve.py`
- **ДЗ 9**: Docker Compose — оркестрация MLflow и сервиса инференса — `homework9/`, `docker-compose yml`, `docker/Dockerfile.mlflow`
- **ДЗ 10**: Kubernetes — развертывание сервиса инференса через Kind — `homework10/`, `namespace.yaml`, `deployment.yaml`, `service.yaml`
- **ДЗ 11**: Kubernetes Config — ConfigMap, Secret, Service — `homework11/`, `configmap.yaml`, `secret.yaml`, `service.yaml`
- **ДЗ 12**: Helm — шаблонизатор для Kubernetes — `homework12/`, `mlops-chart/`
- **ДЗ 13**: CI/CD — автоматические проверки кода через GitHub Actions — `homework13/`, `.github/workflows/ci.yml`
- **ДЗ 14**: Airflow — оркестрация ML пайплайна — `homework14/`, `dags/`
- **ДЗ 15**: Финальный пайплайн и документация `homework15/`, `dags/full_pipeline.py`

## Как запустить

### DVC пайплайн

~~~bash
uv run dvc repro
~~~

### Тесты

~~~bash
uv run pytest -v
~~~

### MLflow эксперимент

~~~bash
# Запустить сервер MLflow (в отдельном терминале)
uv run python -m mlflow server --port 5000

# Запустить тренировку
uv run python train.py --test-size 0.2 --random-state 42
~~~

## Стек

- Python 3.12
- uv (менеджер пакетов)
- DVC (версионирование данных)
- MLflow (трекинг экспериментов)
- pytest (тестирование)
- scikit-learn (ML модели)

Структура репозитория
chemistry_hw1/
├── src/chemistry_hw1/
│   └── main.py            # ДЗ1
├── dvc_homework/          # ДЗ3 (DVC данные)
├── homework6/             # ДЗ6 (профилирование, отчёт)
├── homework7/             # ДЗ7 (ONNX + parity check, отчёт)
├── homework8/             # ДЗ8 (Docker, отчёт)
├── homework9/             # ДЗ9 (Docker Compose, отчёт)
├── homework10/            # ДЗ10 (Kubernetes, отчёт)
├── docker/                # ДЗ8-10 (Dockerfile.train, Dockerfile.serve, Dockerfile.mlflow, Dockerfile.serve-k8s)
├── tests/                 # ДЗ4 (тесты)
├── data/                  # ДЗ5 (MLflow данные)
├── process.py             # ДЗ3/4 (DVC пайплайн)
├── train.py               # ДЗ5 (MLflow тренировка + регистрация)
├── export_onnx.py         # ДЗ7 (экспорт в ONNX + parity check)
├── serve.py               # ДЗ8 (FastAPI сервис инференса)
├── namespace.yaml         # ДЗ10 (namespace mlops)
├── configmap.yaml         # ДЗ10 (конфигурация сервиса)
├── deployment.yaml        # ДЗ10 (Deployment с 3 репликами)
├── service.yaml           # ДЗ10 (NodePort Service)
├── docker-compose.yml     # ДЗ9 (оркестрация сервисов)
├── configmap.yaml         # ДЗ11 (конфигурация сервиса)
├── secret.yaml            # ДЗ11 (секреты)
├── service.yaml           # ДЗ11 (NodePort Service)
├── homework11/            # ДЗ11 (отчёт)
├── mlops-chart/           # ДЗ12 (Helm chart)
│   ├── Chart.yaml
│   ├── values.yaml
│   ├── values-prod.yaml
│   └── templates/
├── homework12/            # ДЗ12 (отчёт)
├── .github/workflows/     # ДЗ13 (GitHub Actions CI)
├── homework13/            # ДЗ13 (отчёт)
├── dags/                  # ДЗ14 (Airflow DAG)
├── homework14/            # ДЗ14 (отчёт)
├── dags/full_pipeline.py  # ДЗ15 (продакшен-DAG)
├── homework15/            # ДЗ15 (финальный отчёт)
├── dvc.yaml, dvc.lock     # DVC конфиг
├── params.yaml            # параметры пайплайна
├── metrics.json           # метрики тренировки
├── parity_report.json     # отчёт проверки паритета (ДЗ7)
├── pyproject.toml         # uv конфиг
├── .dockerignore          # ДЗ8 (что не попадает в образ)
├── README.md              # описание проекта
└── .gitignore             # игноры