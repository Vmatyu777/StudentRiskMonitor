import pandas as pd

from generate import DATA, KEY, generate


def test_dataset():
    df = pd.read_csv(DATA)
    pd.testing.assert_frame_equal(df, generate())
    assert not df.duplicated(KEY).any()
    assert len(df) == 3600 and df.ID.nunique() == 100
    assert set(df.Неделя) == set(range(1, 13)) and df.Дисциплина.nunique() == 3
    example = df[df.ID == "S001"]
    assert example.Долги.sum() == 0
    assert example.tail(9).Балл.mean() < example.head(9).Балл.mean()
