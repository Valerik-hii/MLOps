# ДЗ6: DVC Experiments и профилирование

## Эксперименты DVC

Перебирали параметры test_size и random_state через dvc exp run.
Победитель: withy-rede (test_size=0.3, random_state=42, R2=0.9982).

## Профилирование

Запускали cProfile на train.py.
Вывод: ~80% времени уходит на импорты MLflow и sklearn,
а не на саму тренировку модели.
Отчёт: profile_report.txt, сырые данные: profile_stats.
