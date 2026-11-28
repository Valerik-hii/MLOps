# -*- coding: utf-8 -*-
import csv
from pathlib import Path

DATA_PATH = Path("dvc_homework/raw_data.csv")
METRICS_PATH = Path("metrics.txt")


def load_data(path=None):
    """Читает CSV-файл и возвращает список строк-словарей."""
    if path is None:
        path = DATA_PATH
    with open(path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [row for row in reader]


def calculate_total_mass(rows):
    """Суммирует значения колонки 'mass'."""
    return sum(float(row["mass"]) for row in rows)


def write_metrics(total, path=None):
    """Записывает итоговую сумму в metrics.txt."""
    if path is None:
        path = METRICS_PATH
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"Total mass: {total}\n")


def run_pipeline():
    """Полный пайплайн: чтение => подсчёт => запись."""
    rows = load_data()
    total = calculate_total_mass(rows)
    write_metrics(total)
    print(f"Pipeline finished! Total mass: {total}")
    return total


if __name__ == "__main__":
    run_pipeline()