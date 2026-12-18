import pytest

from generate import generate
from risk import classify, report, weekly


@pytest.mark.parametrize("values,expected", [
    ((75, 3, 0, -9.99, -0.39), "Низкий"),
    ((74, 3, 0, 0, 0), "Средний"),
    ((80, 2.99, 0, 0, 0), "Средний"),
    ((90, 4, 1, 0, 0), "Средний"),
    ((90, 4, 2, 0, 0), "Высокий"),
    ((80, 4, 0, -10, -0.4), "Высокий"),
])
def test_rules(values, expected):
    assert classify(*values)[0] == expected


def test_windows_and_missing():
    df = generate().iloc[:36].copy()
    df["Посещаемость"] = [95] * 27 + [85] * 9
    df["Балл"] = [4.4] * 27 + [4.0] * 9
    assert report(df, weekly(df), 9).iloc[0].Риск == "Низкий"
    row = report(df, weekly(df), 12).iloc[0]
    assert row.Риск == "Высокий" and row.Долги == 0 and "Балл" in row.Факторы
    for broken in [df.iloc[:-1], df.assign(Балл=None), df.assign(Долги=2)]:
        assert report(broken, weekly(broken), 12).iloc[0].Риск == "Нет оценки"
    with pytest.raises(ValueError):
        weekly(df.drop(columns="ID"))
