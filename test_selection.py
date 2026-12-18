from io import BytesIO

import pandas as pd

from generate import generate
from risk import report, weekly
from selection import export, select


def test_selection_export():
    df = generate()
    rows = report(df, weekly(df), 12)
    assert len(select(rows, {"Группа": []})) == 100
    sample = select(rows, {"Группа": ["ИН-10"], "Долги": [0]}, True)
    assert "S001" in sample.ID.values
    assert sample.Группа.eq("ИН-10").all() and sample.Долги.eq(0).all()
    assert set(sample.Риск) <= {"Средний", "Высокий"}
    csv = export(sample)
    assert csv.startswith(b"\xef\xbb\xbf")
    restored = pd.read_csv(BytesIO(csv), sep=";", decimal=",")
    assert restored.ID.tolist() == sample.ID.tolist()
    assert restored.columns.tolist() == sample.columns.tolist()
    assert (restored.Балл - sample.Балл.to_numpy()).abs().max() < 0.001
    assert select(sample, {"Курс": [3]}).empty
