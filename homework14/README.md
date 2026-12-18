# ДЗ 14: Airflow — оркестрация ML пайплайна

## Архитектура решения

Airflow поднят в Docker в режиме `standalone` (webserver + scheduler + SQLite в одном контейнере). Это учебный минимум; в проде используется PostgreSQL + отдельные компоненты scheduler/webserver/worker.

docker run ... apache/airflow:2.10.4 standalone
├── webserver (порт 8090)
├── scheduler (планирует задачи)
└── triggerer (управляет триггерами)

Папка `dags/` примонтирована в контейнер — Airflow автоматически подхватывает оттуда DAG-файлы.

## DAG `ml_pipeline`

Реализует ETL-паттерн для регрессии массы по 3 признакам с ветвлением по качеству модели:

extract_data -> transform_data -> train_model -> validate_and_branch
|
(R2 >= 0.95) | (R2 < 0.95)
export_onnx skip_export


### dags/ml_pipeline.py

```python
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator, BranchPythonOperator
from airflow.exceptions import AirflowSkipException

default_args = {
    'owner': 'mlops',
    'retries': 1,
    'retry_delay': timedelta(minutes=1),
}

with DAG(
    dag_id='ml_pipeline',
    default_args=default_args,
    description='Демо ML пайплайна: extract -> transform -> train -> validate -> (branch) export/skip',
    schedule=None,
    start_date=datetime(2026, 12, 1),
    catchup=False,
    tags=['mlops', 'demo'],
) as dag:

    def extract_data(**kwargs):
        print("Извлекаем синтетические данные: 3 признака -> масса")
        return {'rows': 1000, 'features': 3}

    def transform_data(**kwargs):
        ti = kwargs['ti']
        info = ti.xcom_pull(task_ids='extract_data')
        print(f"Чистим {info['rows']} строк, {info['features']} признаков")
        return {'cleaned': True, 'rows': info['rows']}

    def train_model(**kwargs):
        ti = kwargs['ti']
        t_info = ti.xcom_pull(task_ids='transform_data')
        print(f"Обучаем регрессию на {t_info['rows']} строках")
        return {'r2': 0.97, 'rmse': 0.42, 'model_path': 'data/model.onnx'}

    def validate_and_branch(**kwargs):
        ti = kwargs['ti']
        train_info = ti.xcom_pull(task_ids='train_model')
        r2 = train_info['r2']
        print(f"Валидация: R2 = {r2}")
        if r2 >= 0.95:
            return 'export_onnx'
        return 'skip_export'

    def export_onnx(**kwargs):
        ti = kwargs['ti']
        train_info = ti.xcom_pull(task_ids='train_model')
        print(f"Экспортируем в {train_info['model_path']}, R2={train_info['r2']}")
        return {'exported': True, 'parity': True}

    def skip_export(**kwargs):
        raise AirflowSkipException("R2 ниже порога, экспорт пропущен")

    t1 = PythonOperator(task_id='extract_data', python_callable=extract_data)
    t2 = PythonOperator(task_id='transform_data', python_callable=transform_data)
    t3 = PythonOperator(task_id='train_model', python_callable=train_model)
    t4 = BranchPythonOperator(task_id='validate_and_branch', python_callable=validate_and_branch)
    t5 = PythonOperator(task_id='export_onnx', python_callable=export_onnx)
    t6 = PythonOperator(task_id='skip_export', python_callable=skip_export)

    t1 >> t2 >> t3 >> t4 >> [t5, t6]
```

## Запуск
```bash
docker run -d --name airflow-standalone \
  -p 8090:8080 \
  -v ./dags:/opt/airflow/dags \
  -v ./logs:/opt/airflow/logs \
  -e AIRFLOW__CORE__LOAD_EXAMPLES=False \
  apache/airflow:2.10.4 standalone
```

### Интерфейс: http://localhost:8090 (логин/пароль генерируются при старте, выводятся в docker logs).

Задачи не выполнились до конца в standalone-режиме на Windows из-за ограничения ресурсов Docker Desktop (scheduler падает с SIGKILL! Perhaps out of memory?). 

## Очистка
```bash
docker rm -f airflow-standalone
```

