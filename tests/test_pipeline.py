# -*- coding: utf-8 -*-
"""E2E-тест: запускает весь пайплайн целиком и проверяем результат."""

import pytest

from process import run_pipeline


def test_run_pipeline_end_to_end(tmp_path, monkeypatch):
    """
    Запускаем полный пайплайн на временных данных и проверяем,
    что metrics.txt содержит правильную сумму.
    """
    # 1. Готовит временный CSV с известными данными
    csv_file = tmp_path / "raw_data.csv"
    csv_file.write_text(
        "element,mass\niron,10.0\ncopper,20.0\ngold,30.0\n",
        encoding="utf-8",
    )

    # Куда будет писать результат
    metrics_file = tmp_path / "metrics.txt"

    # 2. Подменяет константы в process.py на временные пути
    monkeypatch.setattr("process.DATA_PATH", csv_file)
    monkeypatch.setattr("process.METRICS_PATH", metrics_file)

    # 3. Запускает пайплайн
    total = run_pipeline()

    # 4. Проверяет результат
    assert total == pytest.approx(60.0)
    assert metrics_file.exists()

    content = metrics_file.read_text(encoding="utf-8")
    assert "Total mass: 60.0" in content