# -*- coding: utf-8 -*-
"""Юнит-тесты для функций обработки данных из process.py."""

import pytest

from process import calculate_total_mass, load_data, write_metrics


#Тесты для load_data

def test_load_data_returns_list_of_dicts(tmp_path):
    """load_data должен читать CSV и возвращать список словарей."""
    csv_file = tmp_path / "sample.csv"
    csv_file.write_text(
        "element,mass\niron,55.85\ncopper,63.55\n",
        encoding="utf-8",
    )

    rows = load_data(csv_file)

    assert isinstance(rows, list)
    assert len(rows) == 2
    assert rows[0]["element"] == "iron"
    assert rows[0]["mass"] == "55.85"


def test_load_data_empty_file(tmp_path):
    """CSV с одним заголовком должен вернуть пустой список."""
    csv_file = tmp_path / "empty.csv"
    csv_file.write_text("element,mass\n", encoding="utf-8")

    rows = load_data(csv_file)

    assert rows == []


#Тесты для calculate_total_mass

def test_calculate_total_mass_sums_values():
    """Функция должна корректно суммировать значения колонки mass."""
    rows = [
        {"element": "iron", "mass": "55.85"},
        {"element": "copper", "mass": "63.55"},
        {"element": "gold", "mass": "196.97"},
    ]

    total = calculate_total_mass(rows)

    # pytest.approx нужен, потому что float-арифметика
    # может дать 316.36999999... вместо 316.37
    assert total == pytest.approx(316.37)


def test_calculate_total_mass_empty_list():
    """Пустой список должен давать сумму 0."""
    assert calculate_total_mass([]) == 0


#Тесты для write_metrics

def test_write_metrics_creates_file_with_content(tmp_path):
    """Функция должна создать файл с правильной строкой."""
    out_file = tmp_path / "metrics.txt"

    write_metrics(316.37, path=out_file)

    assert out_file.exists()
    content = out_file.read_text(encoding="utf-8")
    assert "Total mass: 316.37" in content