# -*- coding: utf-8 -*-
"""ML-эксперимент: линейная регрессия массы элемента по атомному номеру.
Все запуски логируются в MLflow."""

import argparse
import joblib
import mlflow
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split

# 1. Парсим аргументы командной строки
parser = argparse.ArgumentParser(description="Тренировка линейной регрессии")
parser.add_argument("--test-size", type=float, default=0.2, help="Доля тестовой выборки")
parser.add_argument("--random-state", type=int, default=42, help="Сид для воспроизводимости")
args = parser.parse_args()

# 2. Указываем, где работает сервер MLflow
mlflow.set_tracking_uri("http://127.0.0.1:5000")

# 3. Создаём эксперимент (если его нет — создастся автоматически)
mlflow.set_experiment("chemistry-mass-regression")

# 4. Открываем ран (контекстный менеджер: при выходе ран закрывается)
with mlflow.start_run():
    # Читаем данные
    df = pd.read_csv("data/ml_dataset.csv")

    # Признак X = атомный номер, цель y = масса
    X = df[["atomic_number"]]
    y = df["mass"]

    # Делим на train/test
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=args.test_size, random_state=args.random_state
    )

    # Логируем параметры (вход настройки)
    mlflow.log_param("test_size", args.test_size)
    mlflow.log_param("random_state", args.random_state)
    mlflow.log_param("n_samples", len(df))

    # Тренируем модель
    model = LinearRegression()
    model.fit(X_train, y_train)

    # Предсказываем и считаем метрики
    predictions = model.predict(X_test)
    r2 = r2_score(y_test, predictions)
    mse = mean_squared_error(y_test, predictions)

    # Логируем метрики (результат обучения)
    mlflow.log_metric("r2", r2)
    mlflow.log_metric("mse", mse)

    # Сохраняем модель и отправляем её в MLflow как артефакт
    joblib.dump(model, "model.pkl")
    mlflow.log_artifact("model.pkl")

    print(f"R2: {r2:.4f}, MSE: {mse:.4f}")
    print(f"Наклон: {model.coef_[0]:.3f}, Пересечение: {model.intercept_:.3f}")
    print(f"Запущено с test_size={args.test_size}, random_state={args.random_state}")