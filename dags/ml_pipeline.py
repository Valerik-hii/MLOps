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

    # 1. Extract — имитация загрузки данных (в проде: dvc pull / чтение S3)
    def extract_data(**kwargs):
        print("Извлекаем синтетические данные: 3 признака -> масса")
        return {'rows': 1000, 'features': 3, 'source': 'data/raw.csv'}

    # 2. Transform — предобработка (в проде: process.py)
    def transform_data(**kwargs):
        ti = kwargs['ti']
        info = ti.xcom_pull(task_ids='extract_data')
        print(f"Чистим {info['rows']} строк, {info['features']} признаков")
        return {'cleaned': True, 'rows': info['rows']}

    # 3. Train — обучение (в проде: uv run python train.py)
    def train_model(**kwargs):
        ti = kwargs['ti']
        t_info = ti.xcom_pull(task_ids='transform_data')
        print(f"Обучаем регрессию на {t_info['rows']} строках")
        # имитируем метрику
        return {'r2': 0.97, 'rmse': 0.42, 'model_path': 'data/model.onnx'}

    # 4. Validate — проверка качества, ветвление по порогу
    def validate_and_branch(**kwargs):
        ti = kwargs['ti']
        train_info = ti.xcom_pull(task_ids='train_model')
        r2 = train_info['r2']
        print(f"Валидация: R2 = {r2}")
        if r2 >= 0.95:
            print("Модель достаточно хороша -> экспортируем в ONNX")
            return 'export_onnx'
        else:
            print("R2 ниже порога -> пропускаем экспорт, переобучаемся")
            return 'skip_export'

    # 5a. Export — экспорт в ONNX (в проде: uv run python export_onnx.py)
    def export_onnx(**kwargs):
        ti = kwargs['ti']
        train_info = ti.xcom_pull(task_ids='train_model')
        print(f"Экспортируем в {train_info['model_path']}, R2={train_info['r2']}")
        return {'exported': True, 'parity': True}

    # 5b. Skip — ветка "не экспортируем"
    def skip_export(**kwargs):
        raise AirflowSkipException("R2 ниже порога, экспорт пропущен")

    t1 = PythonOperator(task_id='extract_data', python_callable=extract_data)
    t2 = PythonOperator(task_id='transform_data', python_callable=transform_data)
    t3 = PythonOperator(task_id='train_model', python_callable=train_model)
    t4 = BranchPythonOperator(task_id='validate_and_branch', python_callable=validate_and_branch)
    t5 = PythonOperator(task_id='export_onnx', python_callable=export_onnx)
    t6 = PythonOperator(task_id='skip_export', python_callable=skip_export)

    t1 >> t2 >> t3 >> t4 >> [t5, t6]