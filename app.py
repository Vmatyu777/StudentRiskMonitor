import pandas as pd
import streamlit as st

from charts import distribution, trend
from generate import DATA, PROFILE
from risk import COLORS, LEVELS, report, weekly
from selection import export, select

st.set_page_config(page_title="StudentRiskMonitor · Деканат", layout="wide")
st.html("""<style>
.block-container {padding-top: 3.5rem; max-width: 1500px}
h1,h2,h3 {letter-spacing: -0.035em}
[data-testid=stMetricValue] {font-weight: 650}
</style>""")


def reset():
    for key in list(st.session_state):
        if key.startswith("filter_"):
            st.session_state[key] = []


def badge(level):
    color = COLORS[level]
    return f'<span style="color:{color};font-weight:650">● &nbsp;{level}</span>'


try:
    data = pd.read_csv(DATA)
    history = weekly(data)
except (ValueError, OSError, pd.errors.EmptyDataError) as error:
    st.error(f"Не удалось прочитать students.csv. {error}")
    st.stop()

with st.sidebar:
    st.markdown("### :blue[▦] StudentRiskMonitor")
    st.caption("ДЕКАНАТ  /  УЧЕБНЫЙ ПРОТОТИП")
    week = st.slider("Неделя наблюдения", 6, 12, 12)
    st.divider()
    st.subheader("Фильтры")
    summary = report(data, history, week)
    filters = {}
    for name in [*PROFILE[1:], "Риск", "Долги"]:
        options = LEVELS if name == "Риск" else sorted(summary[name].dropna().unique())
        filters[name] = st.multiselect(name, options, placeholder="Все", key="filter_" + name)
    st.button("Сбросить фильтры", on_click=reset, width="stretch")

rows = select(summary, filters)
st.title("Академические риски")
st.caption(f"Недели {week-2}–{week} по сравнению с {week-5}–{week-3}   ·   "
           "Вымышленные данные   ·   Демонстрационная оценка")
page = st.segmented_control("Раздел", ["Обзор", "Группа риска", "Карточка студента"],
                            default="Обзор", selection_mode="single", label_visibility="collapsed")
if page == "Группа риска":
    rows = select(rows, {}, True)
    st.caption("Студенты с высоким и средним риском")
if rows.empty:
    st.info("По этим условиям нет студентов. Измените фильтры или раздел.")
    st.stop()

if page == "Карточка студента":
    sid = st.selectbox("Идентификатор студента", sorted(rows.ID))
    person = rows[rows.ID == sid].iloc[0]
    with st.container(border=True):
        st.markdown(badge(person.Риск) + " риск" if person.Риск != "Нет оценки"
                    else badge(person.Риск), unsafe_allow_html=True)
        st.write(f"{person.Факультет} · {person.Направление} · {person.Курс} курс · "
                 f"{person.Форма} · {person.Группа}")
        st.write(person.Факторы)
        for column, name, change, unit in zip(st.columns(3), ["Посещаемость", "Балл", "Долги"],
                                              ["Δ посещаемости", "Δ балла", None], [" п. п.", "", ""]):
            value = person[name]
            delta = None if not change or pd.isna(person[change]) else f"{person[change]:+.2f}{unit}"
            text = "—" if pd.isna(value) else (str(value) if not change else f"{value:.2f}")
            column.metric(name + (", %" if unit else ""), text, delta)
    series = history[(history.ID == sid) & (history.Неделя <= week)]
    for column, name in zip(st.columns(2), ["Посещаемость", "Балл"]):
        with column.container(border=True):
            st.markdown(f"**{name} по неделям**")
            st.plotly_chart(trend(series, name), config={"displayModeBar": False})
    st.caption("Пунктир обозначает порог. Для оценки используется среднее за три недели.")
    st.subheader(f"Дисциплины · неделя {week}")
    st.dataframe(data[(data.ID == sid) & (data.Неделя == week)].iloc[:, 7:], hide_index=True)
else:
    risk = select(rows, {}, True)
    early = risk[(risk.Долги == 0) & ((risk["Δ посещаемости"] <= -10) | (risk["Δ балла"] <= -0.4))]
    if page != "Группа риска":
        left, right = st.columns([1, 1.35])
        with left.container(border=True):
            st.markdown("**Уровни риска**")
            chart, legend = st.columns(2)
            chart.plotly_chart(distribution(rows), config={"displayModeBar": False})
            for level in LEVELS:
                legend.markdown(f"{badge(level)} &nbsp; <b>{(rows.Риск == level).sum()}</b>",
                                unsafe_allow_html=True)
        with right.container(border=True):
            st.markdown("**Приоритет проверки**")
            a, b = st.columns(2)
            a.metric("В группе риска", len(risk))
            b.metric("Снижение без долгов", len(early))
            st.caption("У этих студентов посещаемость снизилась минимум на 10 п. п. "
                       "или балл упал на 0,4 и более при отсутствии долгов.")
            st.write("Проверить в первую очередь · " + (", ".join(early.ID.head(5)) or "—"))
    title, download = st.columns([3, 1])
    title.subheader(f"Реестр студентов · {len(rows)}")
    download.download_button("Скачать CSV", export(rows), f"students_week_{week}.csv",
                             "text/csv", width="stretch", type="primary")
    visible = ["ID", "Группа", "Риск", "Посещаемость", "Балл", "Долги",
               "Δ посещаемости", "Δ балла", "Факторы", *PROFILE[1:-1]]
    styled = rows[visible].style.map(lambda x: f"color: {COLORS[x]}; font-weight: bold",
                                     subset=["Риск"])
    st.dataframe(styled, hide_index=True, width="stretch", height=390, column_config={
        "Посещаемость": st.column_config.NumberColumn("Посещ., %", format="%.1f"),
        "Балл": st.column_config.NumberColumn(format="%.2f"),
        "Δ посещаемости": st.column_config.NumberColumn("Δ п. п.", format="%+.1f"),
        "Δ балла": st.column_config.NumberColumn(format="%+.2f"),
        "Факторы": st.column_config.TextColumn(width="large"),
    })

with st.expander("Как читать оценку"):
    st.write("По 1 очку дают посещаемость ниже 75%, балл ниже 3, падение посещаемости "
             "от 10 п. п. и балла от 0,4. Каждый активный долг добавляет 1 очко, максимум 2. "
             "0 — низкий риск, 1 — средний, от 2 — высокий. Δ показывает изменение средних "
             "за два трёхнедельных периода. Пропуски могут исключить оценку.")
    st.caption("Пороги не проверялись на реальных данных. Сигнал требует ручной проверки.")
