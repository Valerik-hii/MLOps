# -*- coding: utf-8 -*-
"""ML-эксперимент: линейная регрессия массы элемента по атомному номеру.
Параметры читаются из params.yaml (DVC может их переопределять).
Метрики сохраняются в metrics.json для отслеживания DVC."""

import argparse
import json
import mlflow
import pandas as pd
import yaml
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# 1. Читаем параметры из params.yaml
with open("params.yaml", "r") as f:
    params = yaml.safe_load(f)

# 2. Парсим аргументы командной строки (DVC передаёт их через -S)
parser = argparse.ArgumentParser(description="Тренировка линейной регрессии")
parser.add_argument("--test-size", type=float, default=params["test_size"])
parser.add_argument("--random-state", type=int, default=params["random_state"])
args = parser.parse_args()

TEST_SIZE = args.test_size
RANDOM_STATE = args.random_state

# 3. Подключаемся к MLflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("chemistry-mass-regression")

# 4. Тренировка
with mlflow.start_run():
    df = pd.read_csv("data/ml_dataset.csv")
    X = df[["atomic_number"]]
    y = df["mass"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )

    mlflow.log_param("test_size", TEST_SIZE)
    mlflow.log_param("random_state", RANDOM_STATE)
    mlflow.log_param("n_samples", len(df))

    model = LinearRegression()
    model.fit(X_train, y_train)

    predictions = model.predict(X_test)
    r2 = float(r2_score(y_test, predictions))
    mse = float(mean_squared_error(y_test, predictions))

    mlflow.log_metric("r2", r2)
    mlflow.log_metric("mse", mse)

    mlflow.sklearn.log_model(model, "model")

    # 5. Сохраняем метрики в JSON для DVC
    metrics = {"r2": r2, "mse": mse}
    with open("metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"R2: {r2:.4f}, MSE: {mse:.4f}")
    print(f"Параметры: test_size={TEST_SIZE}, random_state={RANDOM_STATE}")
    
    # 6. Регистрация модели в MLflow Model Registry
    run_id = mlflow.active_run().info.run_id
    model_uri = f"runs:/{run_id}/model"
    model_name = "chemistry-mass-regression"
    
    # Регистрируем модель (создастся Version 1)
    model_details = mlflow.register_model(model_uri, model_name)
    print(f"Модель успешно зарегистрирована в реестре: {model_name}, Version: {model_details.version}")

    # Алиас champion: сервис будет грузить модель по имени, а не по номеру
    client = mlflow.MlflowClient()
    client.set_registered_model_alias(model_name, "champion", model_details.version)
    print(f"Алиас champion назначен версии {model_details.version}")