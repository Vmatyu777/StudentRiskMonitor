import pandas as pd

from generate import KEY, METRICS, PROFILE

LEVELS = ["Высокий", "Средний", "Низкий", "Нет оценки"]
COLORS = dict(zip(LEVELS, ["#BD3649", "#BD7200", "#07836E", "#778399"]))


def classify(att, grade, debts, da, dg):
    factors = []
    points = 0
    for condition, weight, reason in [
        (att < 75, 1, "Посещаемость ниже 75%"),
        (grade < 3, 1, "Балл ниже 3"),
        (da <= -10, 1, "Посещаемость снизилась ≥ 10 п. п."),
        (dg <= -0.4, 1, "Балл снизился ≥ 0,4"),
        (debts > 0, min(2, debts), f"Задолженности ({debts})"),
    ]:
        if condition:
            points += weight
            factors.append(reason)
    return LEVELS[2 - min(2, points)], " • ".join(factors) or "Нет факторов"


def weekly(df):
    if df.empty or not set(PROFILE + KEY + METRICS).issubset(df):
        raise ValueError("Нет наблюдений или отсутствуют обязательные столбцы.")
    if df[PROFILE + KEY[1:]].isna().any().any() or df.duplicated(KEY).any():
        raise ValueError("Проверьте реквизиты и повторяющиеся записи.")
    if df.groupby("ID")[PROFILE[1:]].nunique().gt(1).any().any():
        raise ValueError("У одного ID несколько профилей.")
    data = df.copy()
    for col, low, high in zip(METRICS, [0, 2, 0], [100, 5, 1]):
        values = pd.to_numeric(data[col], errors="coerce")
        data[col] = values.where(values.between(low, high))
    data["Долги"] = data.Долги.where(data.Долги.isin([0, 1]))
    grouped = data.groupby(["ID", "Неделя"])[METRICS]
    result = grouped.agg(dict(zip(METRICS, ["mean", "mean", "sum"])))
    result = result.where(grouped.count() == 3)
    index = pd.MultiIndex.from_product([data.ID.unique(), range(1, 13)], names=["ID", "Неделя"])
    return result.reindex(index).reset_index()


def report(df, history, week):
    if not 6 <= week <= 12:
        raise ValueError("Выберите неделю с 6 по 12.")
    rows = []
    for sid, group in history.groupby("ID"):
        window = group[group.Неделя.between(week - 5, week)]
        recent = window.tail(3)[METRICS[:2]].mean(skipna=False)
        delta = (recent - window.head(3)[METRICS[:2]].mean(skipna=False)).round(8)
        debts = window.Долги.iloc[-1]
        values = [*recent.round(8), debts, *delta]
        if pd.isna(values).any():
            level, reason = LEVELS[-1], "Проверьте полноту наблюдений"
        else:
            values[2] = int(debts)
            level, reason = classify(*values)
        rows.append([sid, week, *values, level, reason])
    columns = ["ID", "Неделя", *METRICS, "Δ посещаемости", "Δ балла", "Риск", "Факторы"]
    summary = pd.DataFrame(rows, columns=columns)
    summary["Долги"] = summary.Долги.astype("Int64")
    summary["Риск"] = pd.Categorical(summary.Риск, LEVELS, ordered=True)
    return df[PROFILE].drop_duplicates().merge(summary).sort_values(["Риск", "ID"])
