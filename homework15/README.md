# ДЗ 15: Финальный пайплайн и документация проекта

Полный ML-пайплайн для регрессии массы молекул по 3 признакам с использованием современных MLOps-инструментов.

## Архитектура

MLOps Pipeline

Git (код) → DVC (данные) → MLflow(эксперименты) 
↓ ↓ ↓
GitHub Actions (CI) → Docker (контейнеры) → K8s (деплой)
↓
Airflow (оркестрация) → Helm (управление релизами) 


## Инструменты и их роль

| Инструмент | Назначение | ДЗ |
| --- | --- | --- |
| **Git** | Версионирование кода, ветвление, PR | 1-2 |
| **uv** | Управление зависимостями и Python | 1 |
| **Ruff** | Линтинг и форматирование кода | 1 |
| **Ty** | Статическая проверка типов | 1 |
| **pytest** | Unit-тесты, покрытие кода | 4 |
| **DVC** | Версионирование данных и моделей | 5-6 |
| **MLflow** | Трекинг экспериментов, Model Registry | 7-8 |
| **ONNX** | Экспорт модели для продакшена | 8 |
| **Docker** | Контейнеризация сервиса инференса | 9-10 |
| **Kubernetes** | Оркестрация контейнеров | 11-12 |
| **Helm** | Шаблонизация K8s манифестов | 12 |
| **GitHub Actions** | CI/CD пайплайны | 13 |
| **Airflow** | Оркестрация ML пайплайна | 14-15 |

## Структура репозитория

chemistry_hw1/
├── src/chemistry_hw1/ # Исходный код (генерация данных, модели)
├── tests/ # Unit-тесты
├── train.py # Обучение модели
├── serve.py # FastAPI сервис инференса
├── export_onnx.py # Экспорт в ONNX
├── process.py # Предобработка данных
├── dags/ # Airflow DAG'и
│ ├── ml_pipeline.py # Демо-DAG (ДЗ14)
│ └── full_pipeline.py # Продакшен-DAG (ДЗ15)
├── mlops-chart/ # Helm chart (ДЗ12)
├── .github/workflows/ # GitHub Actions CI (ДЗ13)
├── homework1-15/ # Отчёты по ДЗ
└── README.md # Документация проекта

## Как запустить

### 1. Клонировать репозиторий

```bash
git clone https://github.com/Valerik-hii/MLOps.git
cd MLOps/chemistry_hw1
```

### 2. Установить зависимости
```bash
uv sync
```

### 3. Запустить обучение
```bash
uv run python train.py --test-size 0.2 --random-state 42
```

### 4. Запустить сервис инференса
```bash
uv run python serve.py
```
API доступен на http://localhost:8000

### 5. Запустить Airflow
```bash
docker run -d --name airflow-standalone \
  -p 8090:8080 \
  -v ./dags:/opt/airflow/dags \
  -v ./logs:/opt/airflow/logs \
  -e AIRFLOW__CORE__LOAD_EXAMPLES=False \
  apache/airflow:2.10.4 standalone
```

Интерфейс: http://localhost:8090
### 6. Запустить CI/CD
При push в main автоматически запускается GitHub Actions workflow:
Lint (Ruff)
Type check (Ty)
Tests (pytest + coverage)