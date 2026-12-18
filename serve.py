import os

import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Модель берется из переменной окружения или из папки data по умолчанию
MODEL_PATH = os.getenv("MODEL_PATH", "data/model.onnx")

# Проверяю, существует ли файл при запуске
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError(f"Модель не найдена по пути: {MODEL_PATH}")

session = ort.InferenceSession(MODEL_PATH, providers=["CPUExecutionProvider"])
input_name = session.get_inputs()[0].name


class Features(BaseModel):
    features: list[list[float]]


@app.get("/health")
def health():
    return {"status": "ok", "model": MODEL_PATH}


@app.post("/predict")
def predict(data: Features):
    try:
        # Преобразует список в формат, который любит ONNX
        input_array = np.array(data.features, dtype=np.float32)
        result = session.run(None, {input_name: input_array})[0]
        return {"predictions": result.tolist()}
    except Exception as e:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(e))
