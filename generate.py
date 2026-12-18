"""Детерминированный учебный набор. Все группы и наблюдения вымышлены."""
from pathlib import Path
from random import Random

import pandas as pd

DATA = Path(__file__).with_name("students.csv")
PROFILE = ["ID", "Факультет", "Направление", "Курс", "Форма", "Группа"]
KEY = ["ID", "Неделя", "Дисциплина"]
METRICS = ["Посещаемость", "Балл", "Долги"]
PROGRAMS = [
    ("Технологии", "Информатика", "ИН"),
    ("Технологии", "Автоматизация", "АВ"),
    ("Экономика", "Управление", "УП"),
    ("Экономика", "Аналитика", "АН"),
]


def generate():
    rng = Random(2026)
    rows = []
    for i in range(100):
        group = i // 10
        faculty, program, prefix = PROGRAMS[group % 4]
        course = group % 3 + 1
        mode = "Очная" if group % 4 < 2 or group >= 6 else "Заочная"
        profile = [f"S{i+1:03}", faculty, program, course, mode, f"{prefix}-{course}{group}"]
        scenario = i % 10
        base = rng.uniform(82, 97)
        grade = rng.uniform(3.7, 4.7)
        for week in range(1, 13):
            decline = max(0, week - 6) if scenario in (0, 1, 2) else 0
            for j, subject in enumerate(["Математика", "Информатика", "Экономика"]):
                attendance = base - decline * 4 - 23 * (scenario == 3)
                score = grade - decline * (0.18 if scenario != 2 else 0)
                debt = int(week >= 8 + j and j < {1: 2, 4: 1}.get(scenario, 0))
                rows.append(profile + [week, subject,
                                       min(100, round(attendance + rng.uniform(-5, 5))),
                                       round(max(2, score + rng.uniform(-0.25, 0.25)), 2),
                                       debt])
    return pd.DataFrame(rows, columns=PROFILE + KEY[1:] + METRICS)


if __name__ == "__main__":
    generate().to_csv(DATA, index=False, encoding="utf-8-sig")
