import json
from pathlib import Path

import mlflow
import numpy as np
import onnxruntime as ort
import pandas as pd
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

# Настройки
TRACKING_URI = "http://127.0.0.1:5000"
MODEL_NAME = "chemistry-mass-regression"
ALIAS = "champion"
ONNX_PATH = Path("data/model.onnx")
REPORT_PATH = Path("parity_report.json")
TOLERANCE = 1e-4

# Подключениек серверу MLflow
mlflow.set_tracking_uri(TRACKING_URI)

# 1. Загрузка модели из реестра по алиасу champion
model_uri = f"models:/{MODEL_NAME}@{ALIAS}"
print(f"Загружаю модель из реестра: {model_uri}")
sklearn_model = mlflow.sklearn.load_model(model_uri)

# 2. Конвертация в ONNX
# У меня 1 признак (atomic_number), поэтому форма входа [None, 1]
# None означает динамический размер батча
initial_type = [("features", FloatTensorType([None, 1]))]
onnx_model = convert_sklearn(sklearn_model, initial_types=initial_type, target_opset=15)

# Сохраняем файл
ONNX_PATH.parent.mkdir(parents=True, exist_ok=True)
with open(ONNX_PATH, "wb") as f:
    f.write(onnx_model.SerializeToString())
print(f"Модель успешно экспортирована в {ONNX_PATH}")

# 3. Parity check (проверка паритета предсказаний)
# Берём последние 50 строк из датасета для теста
df = pd.read_csv("data/ml_dataset.csv")
X = df[["atomic_number"]].tail(50).values.astype(np.float32)

# Предсказание оригинальной sklearn модели
pred_sklearn = sklearn_model.predict(X)

# Предсказание ONNX модели
session = ort.InferenceSession(str(ONNX_PATH), providers=["CPUExecutionProvider"])
input_name = session.get_inputs()[0].name
pred_onnx = session.run(None, {input_name: X})[0].reshape(-1)

# Сравниваем результаты
diff = np.abs(pred_sklearn - pred_onnx)
max_diff = float(diff.max())
mean_diff = float(diff.mean())
passed = max_diff <= TOLERANCE

# Сохраняем отчёт
report = {
    "model_name": MODEL_NAME,
    "alias": ALIAS,
    "max_absolute_difference": max_diff,
    "mean_absolute_difference": mean_diff,
    "tolerance": TOLERANCE,
    "parity_check_passed": passed,
}

with open(REPORT_PATH, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)

print(f"Parity check: max diff = {max_diff:.8f}, passed = {passed}")
if not passed:
    raise ValueError("Ошибка: ONNX-предсказания не совпадают со sklearn.")
