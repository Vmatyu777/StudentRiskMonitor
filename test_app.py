from streamlit.testing.v1 import AppTest

from charts import distribution, trend
from generate import generate
from risk import report, weekly


def test_plots():
    df = generate()
    history = weekly(df)
    rows = report(df, history, 12)
    assert list(distribution(rows).data[0].values) == [26, 24, 50, 0]
    series = history[history.ID == "S001"]
    for key, threshold in [("Посещаемость", 75), ("Балл", 3)]:
        fig = trend(series, key)
        assert list(fig.data[0].x) == list(range(1, 13))
        assert list(fig.data[0].y) == series[key].round(2).tolist()
        assert fig.layout.shapes[0].y0 == threshold


def test_navigation():
    app = AppTest.from_file("app.py", default_timeout=20).run()
    assert not app.exception and len(app.dataframe[0].value) == 100
    app.get("button_group")[0].set_value("Группа риска").run()
    assert len(app.dataframe[0].value) == 50
    app.multiselect[5].select("Низкий").run()
    assert app.info
    app.button[0].click().run()
    assert len(app.dataframe[0].value) == 50
    app.get("button_group")[0].set_value("Карточка студента").run()
    app.slider[0].set_value(9).run()
    assert not app.exception and len(app.get("plotly_chart")) == 2
    assert len(app.dataframe[0].value) == 3


def test_reset_filters():
    app = AppTest.from_file("app.py", default_timeout=20).run()
    app.slider[0].set_value(9).run()
    values = ["Технологии", "Информатика", 1, "Очная", "ИН-10", "Низкий", 0]
    for field, value in zip(app.multiselect, values, strict=True):
        field.select(value)
    app.run()
    assert all(field.value for field in app.multiselect)
    assert 0 < len(app.dataframe[0].value) < 100

    app.button[0].click().run()
    assert not app.exception
    assert app.slider[0].value == 9
    assert len(app.dataframe[0].value) == 100
    assert len(app.multiselect) == 7
    for field in app.multiselect:
        assert field.value == []
        # Очистка на сервере должна также обновить уже отрисованный виджет.
        assert field.proto.set_value and not field.proto.raw_values
