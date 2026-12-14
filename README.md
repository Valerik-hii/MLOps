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
├── tests/                 # ДЗ4 (тесты)
├── data/                  # ДЗ5 (MLflow данные)
├── process.py             # ДЗ3/4 (DVC пайплайн)
├── train.py               # ДЗ5 (MLflow тренировка + регистрация модели)
├── export_onnx.py         # ДЗ7 (экспорт в ONNX + parity check)
├── dvc.yaml, dvc.lock     # DVC конфиг
├── params.yaml            # параметры пайплайна
├── metrics.json           # метрики тренировки
├── parity_report.json     # отчёт проверки паритета (ДЗ7)
├── pyproject.toml         # uv конфиг
├── README.md              # описание проекта
└── .gitignore             # игноры